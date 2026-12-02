"""Single-user web UI; reuse desktop configuration, process and metric services."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import ipaddress
import json
import math
import mimetypes
import os
from pathlib import Path, PureWindowsPath
import secrets
import shutil
import signal
import subprocess
import sys
import threading
from urllib.parse import urlsplit

import yaml

from config import config
from src.core.training_config import (
    TrainOptions, inspect_dataset, prepare_output_root, prepare_training, save_run_config,
)
from src.core.training_metrics import calculate_metrics, read_metrics
from src.train.training_process import TrainingProcess

WEB_CONFIG = config.CODE_PATH / "config" / "web.yml"
WEB_ASSETS = Path(__file__).parent / "web"
ACTIVE = {"starting", "running", "stopping", "detached"}
ARTIFACT_SUFFIXES = {".json", ".yml", ".yaml", ".png", ".csv", ".log"}


def read_yaml(path: Path) -> dict:
    """Read a mapping without importing model or desktop dependencies."""
    value = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"A YAML mapping is required: {path.name}")
    return value


def tail(path: Path, limit: int = 160_000) -> str:
    """Read a bounded UTF-8 console tail while the worker may still be writing."""
    if not path.is_file():
        return ""
    with path.open("rb") as stream:
        stream.seek(max(0, path.stat().st_size - limit))
        return stream.read(limit).decode("utf-8", errors="replace")


class Trainer:
    """Own one child; HTTPServer serializes commands and periodic process polling."""

    def __init__(self, settings: dict) -> None:
        self.root = (config.ROOT_PATH / settings["path_root"]).resolve()
        if not self.root.is_dir():
            raise ValueError("Configured path_root must be an existing directory")
        self.jobs_dir = self.path(settings["state_dir"])
        self.process = TrainingProcess()
        self.job: dict | None = None
        self.refresh_seconds = settings["refresh_seconds"]

    def path(self, value: str) -> Path:
        """Resolve browser paths inside the configured root, including symlinks."""
        if (not isinstance(value, str) or not value.strip() or "\\" in value
                or PureWindowsPath(value).drive or Path(value).is_absolute()):
            raise ValueError("Use a relative path with forward slashes")
        path = (self.root / value.strip()).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("The path must stay inside the configured root")
        return path

    def relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def defaults(self) -> dict:
        params = read_yaml(config.PARAMS_YAML_PATH)
        dataset = read_yaml(config.DATASET_YAML_PATH)
        train, evaluation = params["train"], params["eval"]
        catalogs = {kind: list(read_yaml(config.RTDETR_PATH / "configs/defaults"
                                        / kind / "index.yml")["presets"])
                    for kind in ("backbones", "teachers")}
        common = dict(backbone=params["model"]["backbone"],
                      device=params["runtime"]["device"], seed=params["runtime"]["seed"])
        return dict(
            **catalogs, refresh_seconds=self.refresh_seconds,
            output_root=config.OUTPUT_ROOT.as_posix(),
            train=dict(**common, teacher=params["model"]["teacher"], weight_mode=0,
                       epochs=train["epoches"], image_size=train["imgsz"],
                       batch_size=train["loader"]["total_batch_size"],
                       workers=train["loader"]["num_workers"], amp=train["use_amp"],
                       ema=train["use_ema"], optimizer=train["optimizer"]["type"],
                       lr=train["optimizer"]["lr"], backbone_lr=train["optimizer"]["backbone_lr"],
                       weight_decay=train["optimizer"]["weight_decay"],
                       scheduler=train["scheduler"]["name"], warmup=train["scheduler"]["warmup_iter"],
                       augmentation=dataset["augmentation"]["enabled"], run_name=""),
            eval=dict(**common, image_size=evaluation["imgsz"],
                      batch_size=evaluation["loader"]["total_batch_size"],
                      workers=evaluation["loader"]["num_workers"], split="val",
                      conf_threshold=evaluation.get("val_conf_threshold", .25),
                      iou_threshold=evaluation.get("val_match_iou_threshold", .5), run_name=""),
        )

    def browse(self, value: str, kind: str) -> dict:
        root = self.path(value)
        if kind not in ("folder", "weight") or not root.is_dir():
            raise ValueError("Choose an existing directory")
        entries = []
        for path in root.iterdir():
            if path.name.startswith(".") or not path.resolve().is_relative_to(self.root):
                continue
            directory = path.is_dir()
            if directory or kind == "weight" and path.suffix.lower() in (".pth", ".pt"):
                entries.append(dict(name=path.name, path=self.relative(path), directory=directory))
        entries.sort(key=lambda item: (not item["directory"], item["name"].lower()))
        return dict(path=self.relative(root), parent=self.relative(root.parent)
                    if root != self.root else None, entries=entries[:500], truncated=len(entries) > 500)

    def dataset(self, value: str) -> dict:
        root = self.path(value)
        names, annotations = inspect_dataset(root)
        for split, path in annotations.items():
            for child in (path, root / "images" / split, root / "labels" / split):
                self.path(self.relative(child))
        return dict(path=self.relative(root), names=names, splits=list(annotations))

    def weight(self, value: str) -> dict:
        path = self.path(value)
        if not path.is_file() or path.suffix.lower() not in (".pt", ".pth"):
            raise ValueError("Select an existing .pt or .pth checkpoint")
        return dict(path=self.relative(path), name=path.name)

    def output(self, value: str) -> dict:
        root = self.path(value)
        for parent in (config.RUNS_FOLDER, config.LOGS_FOLDER):
            for mode in ("train", "eval", "predict"):
                self.path(self.relative(root / parent / mode))
        prepare_output_root(root)
        return dict(path=self.relative(root), runs=config.RUNS_FOLDER, logs=config.LOGS_FOLDER)

    def _save(self, job: dict) -> None:
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        path = self.jobs_dir / f"{job['id']}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(job, allow_nan=False), encoding="utf-8")
        temporary.replace(path)

    def refresh(self) -> None:
        if self.job is None or self.job["status"] not in ACTIVE:
            return
        code = self.process.poll()
        if code is not None:
            self.job.update(status="stopped" if self.process.stop_requested else
                            "completed" if code == 0 else "failed", exit_code=code)
            self._save(self.job)

    def history(self) -> list[dict]:
        self.refresh()
        jobs = []
        for path in sorted(self.jobs_dir.glob("*.json"), reverse=True)[:100]:
            job = json.loads(path.read_text(encoding="utf-8"))
            if job["status"] in ACTIVE and (not self.job or job["id"] != self.job["id"]):
                status = self.path(job["run_dir"]) / "process_status.json"
                if status.is_file():
                    code = json.loads(status.read_text(encoding="utf-8"))["exit_code"]
                    job.update(status="completed" if code == 0 else "failed", exit_code=code)
                    self._save(job)
                else:
                    job["status"] = "detached"
            jobs.append(job)
        return jobs

    def start(self, payload: dict) -> dict:
        """Validate form values, prepare shared YAML, and launch one owned worker."""
        if any(job["status"] in ACTIVE for job in self.history()):
            raise ValueError("A job is already active. Wait for it to finish before starting another.")
        mode = payload["mode"]
        if mode not in ("train", "eval"):
            raise ValueError("Choose Train or Eval")
        defaults = self.defaults()
        values = payload["settings"]
        if not isinstance(values, dict) or set(values) - set(defaults[mode]):
            raise ValueError("Unknown settings")
        values = defaults[mode] | values
        for key, default in defaults[mode].items():
            value = values[key]
            if type(default) is float:
                valid = type(value) in (int, float) and math.isfinite(value) and value >= 0
            else:
                valid = type(value) is type(default)
            if not valid:
                raise ValueError(f"Invalid {key}")
        for key in ("epochs", "image_size", "batch_size", "workers", "seed", "warmup"):
            if key in values and values[key] < (1 if key in ("epochs", "image_size", "batch_size") else 0):
                raise ValueError(f"Invalid {key}")
        if values["backbone"] not in defaults["backbones"]:
            raise ValueError("Unknown backbone")
        device = values["device"]
        if device != "cpu" and not (device.startswith("cuda:") and device[5:].isdigit()):
            raise ValueError("Device must be cpu or cuda:<index>")
        dataset_info = self.dataset(payload["dataset_root"])
        dataset_root = self.path(dataset_info["path"])
        names, annotations = inspect_dataset(dataset_root)
        weight = None
        if payload.get("weights"):
            weight = self.path(self.weight(payload["weights"])["path"])
        if mode == "train":
            if values["teacher"] not in defaults["teachers"]:
                raise ValueError("Unknown teacher")
            if values["weight_mode"] not in (0, 2, 3):
                raise ValueError("Choose from scratch, fine-tune or resume")
            if values["optimizer"] != "AdamW" or values["scheduler"] != "cosine":
                raise ValueError("Unsupported optimizer or scheduler")
            if not {"train", "val"}.issubset(annotations):
                raise ValueError("Training requires train and val splits")
            if values["weight_mode"] in (2, 3) and weight is None:
                raise ValueError("Select a checkpoint for fine-tuning or resume")
        elif weight is None or values["split"] not in annotations or values["split"] not in ("val", "test"):
            raise ValueError("Evaluation requires a checkpoint and a populated val/test split")
        if mode == "eval" and any(not 0 <= values[key] <= 1 for key in ("conf_threshold", "iou_threshold")):
            raise ValueError("Thresholds must be between zero and one")
        output = self.path(self.output(payload["output_root"])["path"])
        runs, logs = str(output / config.RUNS_FOLDER / mode), str(output / config.LOGS_FOLDER / mode)
        if mode == "train":
            run = prepare_training(TrainOptions(dataset=dataset_root, class_names=names,
                annotations=annotations, weights=weight, runs=runs, logs=logs, **values))
        else:
            params, dataset = read_yaml(config.PARAMS_YAML_PATH), read_yaml(config.DATASET_YAML_PATH)
            params["model"]["backbone"] = values["backbone"]
            params["runtime"].update(device=device, seed=values["seed"])
            dataset.update(root=str(dataset_root), names=dict(enumerate(names)), num_classes=len(names))
            for split in ("train", "val", "test"):
                dataset[split] = dict(img_folder=f"images/{split}", ann_file=str(annotations[split])) if split in annotations else None
            params["eval"]["weights"]["rtdetr"] = str(weight)
            params["eval"].update(imgsz=values["image_size"], split=values["split"],
                val_conf_threshold=values["conf_threshold"], val_match_iou_threshold=values["iou_threshold"],
                loader=dict(total_batch_size=values["batch_size"], num_workers=values["workers"]),
                output=dict(run_name=values["run_name"], runs=runs, logs=logs))
            run = save_run_config(params, dataset, mode)
        self.job = dict(id=datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f"), mode=mode,
            name=run.params_path.parent.name, run_dir=self.relative(run.params_path.parent),
            metrics=self.relative(run.metrics_path), epochs=run.epochs, status="starting", exit_code=None,
            console=self.relative(run.params_path.parent / "process_console.log"),
            created_at=datetime.now(timezone.utc).isoformat())
        self._save(self.job)
        try:
            self.process.start(run, mode=mode)
        except OSError:
            self.job.update(status="failed", exit_code=-1)
            self._save(self.job)
            raise
        self.job.update(status="running", pid=self.process.process.pid)
        self._save(self.job)
        return self.job

    def stop(self) -> dict:
        self.refresh()
        if self.job and self.job["status"] in ACTIVE:
            self.process.stop()
            self.job["status"] = "stopping"
            self._save(self.job)
        return self.job or {}

    def close(self) -> None:
        """Stop this server's worker tree and persist its final state before exit."""
        self.process.close()
        self.refresh()

    def status(self, job_id: str = "") -> dict:
        jobs = self.history()
        active = next((job for job in jobs if job["status"] in ACTIVE), None)
        selected = next((job for job in jobs if job["id"] == job_id), None)
        selected = selected or active or (jobs[0] if jobs else None)
        result = dict(history=jobs, active=active, job=selected, console="", metrics={}, report=None,
                      evaluation={}, artifacts=[], can_stop=bool(active and self.job
                      and active["id"] == self.job["id"] and active["status"] == "running"))
        if selected is None:
            return result
        run_dir = self.path(selected["run_dir"])
        result["console"] = tail(self.path(selected["console"]))
        result["metrics"] = asdict(calculate_metrics(read_metrics(self.path(selected["metrics"])), selected["epochs"]))
        reports = run_dir / "validation" if selected["mode"] == "train" else run_dir
        if selected["status"] not in ACTIVE:
            for name, key in (("report.json", "report"), ("metrics.json", "evaluation")):
                path = reports / name
                if path.is_file():
                    try:
                        result[key] = json.loads(path.read_text(encoding="utf-8"))
                    except json.JSONDecodeError:
                        pass
        for folder in (run_dir, reports):
            if folder.is_dir():
                for path in folder.iterdir():
                    name = path.relative_to(run_dir).as_posix()
                    if path.is_file() and path.suffix in ARTIFACT_SUFFIXES and name not in result["artifacts"]:
                        result["artifacts"].append(name)
        return result

    def artifact(self, job_id: str, name: str) -> Path:
        job = next((job for job in self.history() if job["id"] == job_id), None)
        if job is None or not isinstance(name, str):
            raise ValueError("Unknown run or artifact")
        root = self.path(job["run_dir"])
        path = (root / name).resolve()
        if (not path.is_relative_to(root) or not path.is_file()
                or path.suffix not in ARTIFACT_SUFFIXES):
            raise ValueError("Artifact not found")
        return path


class TrainerServer(HTTPServer):
    """Serial HTTP service with token authentication and an explicit peer-IP allowlist."""

    def __init__(self, address: tuple[str, int], settings: dict) -> None:
        self.allowed_clients = {ipaddress.ip_address(value) for value in settings["allowed_clients"]}
        if not self.allowed_clients:
            raise ValueError("allowed_clients must contain at least one IP")
        self.token = secrets.token_urlsafe(32)
        self.trainer = Trainer(settings)
        super().__init__(address, Handler)

    def verify_request(self, request, client_address) -> bool:
        return ipaddress.ip_address(client_address[0]) in self.allowed_clients

    def service_actions(self) -> None:
        self.trainer.refresh()

    def server_close(self) -> None:
        try:
            self.trainer.close()
        finally:
            super().server_close()


class Handler(BaseHTTPRequestHandler):
    def setup(self) -> None:
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, format: str, *args) -> None:
        pass

    def send_headers(self, status: int, size: int, content_type: str, filename: str = "") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()

    def respond(self, status: int, data: dict) -> None:
        body = json.dumps(data, allow_nan=False).encode("utf-8")
        self.send_headers(status, len(body), "application/json; charset=utf-8")
        self.wfile.write(body)

    def do_GET(self) -> None:
        assets = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                  "/style.css": ("style.css", "text/css")}
        asset = assets.get(urlsplit(self.path).path)
        if asset is None:
            self.respond(404, {"error": "Not found"})
            return
        name, content_type = asset
        body = (WEB_ASSETS / name).read_bytes()
        self.send_headers(200, len(body), content_type + "; charset=utf-8")
        self.wfile.write(body)

    def do_POST(self) -> None:
        if not secrets.compare_digest(self.headers.get("X-Trainer-Token", "").encode(),
                                      self.server.token.encode()):
            self.respond(403, {"error": "Access token rejected. Open the URL printed by run_web."})
            return
        origin = self.headers.get("Origin")
        if origin and urlsplit(origin).netloc != self.headers.get("Host"):
            self.respond(403, {"error": "Origin rejected"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 64_000:
                raise ValueError("Invalid request size")
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("A JSON object is required")
            trainer = self.server.trainer
            if self.path == "/api/artifact":
                path = trainer.artifact(payload["id"], payload["name"])
                with path.open("rb") as stream:
                    self.send_headers(200, path.stat().st_size, mimetypes.guess_type(path.name)[0] or "application/octet-stream", path.name)
                    shutil.copyfileobj(stream, self.wfile)
                return
            routes = {"/api/defaults": lambda: trainer.defaults(),
                      "/api/browse": lambda: trainer.browse(payload["path"], payload["kind"]),
                      "/api/dataset": lambda: trainer.dataset(payload["path"]),
                      "/api/weight": lambda: trainer.weight(payload["path"]),
                      "/api/output": lambda: trainer.output(payload["path"]),
                      "/api/start": lambda: trainer.start(payload),
                      "/api/stop": lambda: trainer.stop(),
                      "/api/status": lambda: trainer.status(payload.get("id", ""))}
            if self.path not in routes:
                self.respond(404, {"error": "Not found"})
                return
            self.respond(200, routes[self.path]())
        except (ValueError, TypeError, KeyError, OSError, yaml.YAMLError, subprocess.SubprocessError) as error:
            self.respond(400, {"error": str(error)})


def main() -> None:
    """Serve the UI and stop owned jobs on shutdown or launcher pipe closure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=WEB_CONFIG)
    parser.add_argument("--host")
    parser.add_argument("--port", type=int)
    parser.add_argument("--parent-pipe", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    settings = read_yaml(args.config)
    if args.host is not None:
        settings["host"] = args.host
    if args.port is not None:
        settings["port"] = args.port
    if type(settings["port"]) is not int or not 1 <= settings["port"] <= 65535:
        parser.error("port must be between 1 and 65535")
    if type(settings["refresh_seconds"]) is not int or settings["refresh_seconds"] < 1:
        parser.error("refresh_seconds must be a positive integer")
    server = TrainerServer((settings["host"], settings["port"]), settings)
    print(f"Listening on {settings['host']}:{server.server_port}", flush=True)
    print(f"Open: http://127.0.0.1:{server.server_port}/#token={server.token}", flush=True)
    print("Use an SSH tunnel for remote access. Closing run_web stops this server's jobs.", flush=True)
    def interrupt(signum, frame):
        raise KeyboardInterrupt
    signals = [signal.SIGINT, signal.SIGTERM]
    signals += [getattr(signal, name) for name in ("SIGHUP", "SIGBREAK")
                if hasattr(signal, name)]
    handlers = {number: signal.signal(number, interrupt) for number in signals}
    if args.parent_pipe:
        def watch_parent():
            # EOF also arrives if the launcher is killed without running finally.
            sys.stdin.buffer.read()
            server.shutdown()

        threading.Thread(target=watch_parent, daemon=True).start()
    try:
        server.serve_forever(poll_interval=.5)
    except KeyboardInterrupt:
        pass
    finally:
        for number in handlers:
            signal.signal(number, signal.SIG_IGN)
        try:
            server.server_close()
        finally:
            for number, handler in handlers.items():
                signal.signal(number, handler)


if __name__ == "__main__":
    main()
