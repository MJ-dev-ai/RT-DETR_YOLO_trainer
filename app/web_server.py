"""Single-user Trainer HTTP API; owns one training process and its saved inputs."""
import argparse
import copy
import json
import math
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

import yaml

from config import config


def read_yaml(path: Path) -> dict:
    """Read a YAML mapping, rejecting empty or non-mapping input."""
    value = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"A YAML mapping is required: {path}")
    return value


def inspect_dataset(root: Path) -> dict:
    """Inspect the desktop app's dataset layout without modifying source files."""
    root = root.resolve()
    source = next((root / name for name in ("data.yaml", "data.yml")
                   if (root / name).is_file()), None)
    if source is None:
        raise ValueError("The dataset folder must contain data.yaml or data.yml")
    names = read_yaml(source).get("names")
    if isinstance(names, dict):
        if (any(type(key) is not int for key in names)
                or sorted(names) != list(range(len(names)))):
            raise ValueError("Class IDs must be consecutive integers starting at zero")
        names = list(names.values()) if not names else [names[i] for i in range(len(names))]
    if (not isinstance(names, list) or not names
            or any(not isinstance(name, str) or not name.strip() for name in names)):
        raise ValueError("A valid list of class names is required")
    splits = {}
    for split in ("train", "val", "test"):
        images = root / "images" / split
        labels = root / "labels" / split
        annotation = root / "annotations" / f"instances_{split}.json"
        if (images.is_dir() and labels.is_dir() and annotation.is_file()
                and any(p.is_file() for p in images.iterdir())
                and any(p.is_file() for p in labels.iterdir())):
            splits[split] = {"img_folder": str(images), "ann_file": str(annotation)}
    if not {"train", "val"}.issubset(splits):
        raise ValueError("Train/val images, labels and annotations/instances_*.json are required")
    return {"root": str(root), "names": names, "splits": splits}


def prepare_inputs(root: Path, payload: dict) -> tuple[dict, dict]:
    """Validate web inputs and freeze independent per-run training configuration."""
    params = yaml.safe_load(payload["params_yaml"])
    dataset = yaml.safe_load(payload["dataset_yaml"])
    if not isinstance(params, dict) or not isinstance(dataset, dict):
        raise ValueError("Configuration must be a YAML mapping")
    params, dataset = copy.deepcopy(params), copy.deepcopy(dataset)
    info = inspect_dataset(root / payload["dataset_root"])
    dataset.update(root=info["root"], names=dict(enumerate(info["names"])),
                   num_classes=len(info["names"]))
    for split in ("train", "val", "test"):
        dataset[split] = info["splits"].get(split)
    for kind, key in (("backbones", "backbone"), ("teachers", "teacher")):
        presets = read_yaml(root / "externals/rtdetrv4/configs/defaults" / kind / "index.yml")
        if params["model"][key] not in presets["presets"]:
            raise ValueError(f"Unknown {key}")
    train = params["train"]
    for key, value, minimum in (
        ("epoches", train["epoches"], 1), ("imgsz", train["imgsz"], 1),
        ("batch", train["loader"]["total_batch_size"], 1),
        ("workers", train["loader"]["num_workers"], 0),
    ):
        if type(value) is not int or value < minimum:
            raise ValueError(f"{key}: An integer greater than or equal to {minimum} is required")
    for key in ("lr", "backbone_lr", "weight_decay"):
        value = train["optimizer"][key]
        if (type(value) not in (int, float) or not math.isfinite(value)
                or value < 0):
            raise ValueError(f"Invalid optimizer.{key}")
    weights = params["weights"]
    if weights.get("download"):
        raise ValueError("Automatic weight download is not supported in the web UI")
    if weights.get("resume"):
        if not (root / weights["root"] / weights["filename"]).is_file():
            raise ValueError("Resume checkpoint not found")
    epochs = train["epoches"]
    scheduler = train["scheduler"]
    if "flat_epoch" in scheduler:
        scheduler["flat_epoch"] = min(scheduler["flat_epoch"], epochs - 1)
    augmentation = dataset.setdefault("augmentation", {})
    for section, key in (("schedule", "epoch"), ("mixup", "mixup_epochs")):
        if key in augmentation.get(section, {}):
            augmentation[section][key] = [min(value, epochs)
                                         for value in augmentation[section][key]]
    name = params["output"].get("run_name") or datetime.now().strftime("web_%Y%m%d_%H%M%S_%f")
    if name in (".", "..") or any(char in name for char in '<>:"/\\|?*'):
        raise ValueError("Run name must be a folder name without path separators")
    params["output"]["run_name"] = name
    return params, dataset


def tail(path: Path, limit: int = 160_000) -> str:
    """Read a bounded UTF-8 log tail while a child may still be writing."""
    if not path.is_file():
        return ""
    with path.open("rb") as stream:
        stream.seek(max(0, path.stat().st_size - limit))
        return stream.read(limit).decode("utf-8", errors="replace")


class Trainer:
    """Own a child process; HTTPServer serializes start/stop/status operations."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.jobs_dir = root / "output/web_jobs"
        self.process: subprocess.Popen | None = None
        self.job: dict | None = None

    def defaults(self) -> dict:
        """Return editable configuration and the repository's model catalogs."""
        result = {f"{name}_yaml": (self.root / f"config/{name}.yml").read_text(encoding="utf-8")
                  for name in ("params", "dataset")}
        result["params"] = read_yaml(self.root / "config/params.yml")
        result["root"] = str(self.root)
        for kind in ("backbones", "teachers"):
            result[kind] = list(read_yaml(self.root / "externals/rtdetrv4/configs/defaults"
                                          / kind / "index.yml")["presets"])
        return result

    def _save(self) -> None:
        path = self.jobs_dir / f"{self.job['id']}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.job, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)

    def refresh(self) -> None:
        if self.process is not None and self.process.poll() is not None:
            code = self.process.returncode
            self.job.update(status="completed" if code == 0 else "failed", exit_code=code)
            self.process = None
            self._save()

    def start(self, payload: dict) -> dict:
        """Snapshot settings and launch training without shell interpolation."""
        self.refresh()
        if self.process is not None:
            raise ValueError("Training is already running")
        params, dataset = prepare_inputs(self.root, payload)
        # Form values override the full YAML at the request boundary.
        run_name = params["output"]["run_name"]
        run_dir = (self.root / params["output"]["runs"] / run_name).resolve()
        log_dir = (self.root / params["output"]["logs"] / run_name).resolve()
        run_dir.mkdir(parents=True, exist_ok=False)
        log_dir.mkdir(parents=True, exist_ok=True)
        params["output"].update(runs=str(run_dir.parent), logs=str(log_dir.parent))
        params["logging"].update(console_file=str(log_dir / "train_console.log"),
                                 metrics_file=str(log_dir / "metrics.jsonl"))
        for name, values in (("params", params), ("dataset", dataset)):
            (run_dir / f"{name}.yml").write_text(
                yaml.safe_dump(values, allow_unicode=True, sort_keys=False), encoding="utf-8")
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self.job = {"id": datetime.now().strftime("%Y%m%d_%H%M%S_%f"), "name": run_name,
                    "run_dir": str(run_dir), "log_dir": str(log_dir),
                    "epochs": params["train"]["epoches"], "status": "starting",
                    "console": str(run_dir / "web_console.log"), "exit_code": None}
        self._save()
        try:
            with Path(self.job["console"]).open("wb") as output:
                self.process = subprocess.Popen(
                    [sys.executable, "-u", "-m", "src.train.training_process", "--params",
                     str(run_dir / "params.yml"), "--dataset", str(run_dir / "dataset.yml")],
                    cwd=self.root, stdout=output, stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"},
                    start_new_session=os.name != "nt",
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
                )
        except OSError:
            self.job["status"] = "failed"
            self._save()
            raise
        self.job["status"] = "running"
        self._save()
        return self.job

    def stop(self) -> dict:
        """Stop the complete owned process group and wait before allowing restart."""
        self.refresh()
        if self.process is None:
            return self.job or {}
        process = self.process
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           check=True, capture_output=True)
        else:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            # Kill surviving data-loader workers in the owned session as well.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait(timeout=10)
        self.process = None
        self.job.update(status="stopped", exit_code=process.returncode)
        self._save()
        return self.job

    def status(self, job_id: str = "") -> dict:
        """Return persisted history, bounded logs, and complete epoch JSON records."""
        self.refresh()
        history = []
        for path in sorted(self.jobs_dir.glob("*.json"), reverse=True)[:100]:
            item = json.loads(path.read_text(encoding="utf-8"))
            if item["status"] in ("starting", "running") and (
                    not self.job or item["id"] != self.job["id"]):
                item["status"] = "unknown"
            history.append(item)
        selected = next((job for job in history if job["id"] == job_id), None)
        if selected is None:
            selected = self.job or (history[0] if history else None)
        records = []
        console = ""
        if selected:
            console = tail(Path(selected["console"]))
            for line in tail(Path(selected["log_dir"]) / "metrics.jsonl", 2_000_000).splitlines():
                try:
                    value = json.loads(line)
                    if isinstance(value, dict) and "epoch" in value:
                        records.append(value)
                except ValueError:
                    continue
        return {"active": self.job if self.process else None, "job": selected,
                "history": history, "console": console, "records": records}


class TrainerServer(HTTPServer):
    """Own request authentication and the single-user trainer service."""

    def __init__(self, address: tuple[str, int], root: Path) -> None:
        self.trainer = Trainer(root)
        self.token = secrets.token_urlsafe(32)
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    def setup(self) -> None:
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, format: str, *args) -> None:
        pass

    def respond(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        assets = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                  "/style.css": ("style.css", "text/css")}
        if self.path in assets:
            filename, kind = assets[self.path]
            self.respond(200, (Path(__file__).parent / "web" / filename).read_bytes(),
                         f"{kind}; charset=utf-8")
        else:
            self.respond(404, b"Not found", "text/plain")

    def do_POST(self) -> None:
        if not secrets.compare_digest(self.headers.get("X-Trainer-Token", ""), self.server.token):
            self.respond(403, b'{"error":"Check the access token"}', "application/json")
            return
        # Disallow cross-origin browser requests even if a token was copied.
        origin = self.headers.get("Origin")
        if origin and urlsplit(origin).netloc != self.headers.get("Host"):
            self.respond(403, b'{"error":"Origin rejected"}', "application/json")
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1_000_000:
                raise ValueError("Invalid request size")
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("JSON object required")
            trainer = self.server.trainer
            if self.path == "/api/defaults":
                result = trainer.defaults()
            elif self.path == "/api/dataset":
                result = inspect_dataset(trainer.root / payload["root"])
            elif self.path == "/api/config":
                params = yaml.safe_load(payload["yaml"])
                if not isinstance(params, dict):
                    raise ValueError("A YAML mapping is required")
                result = {"params": params}
            elif self.path == "/api/start":
                params = yaml.safe_load(payload["params_yaml"])
                for dotted, value in payload.pop("fields", {}).items():
                    target = params
                    parts = dotted.split(".")
                    for key in parts[:-1]:
                        target = target[key]
                    target[parts[-1]] = value
                payload["params_yaml"] = yaml.safe_dump(params)
                result = trainer.start(payload)
            elif self.path == "/api/stop":
                result = trainer.stop()
            elif self.path == "/api/status":
                result = trainer.status(payload.get("id", ""))
            else:
                self.respond(404, b'{"error":"Not found"}', "application/json")
                return
            self.respond(200, json.dumps(result, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        except (ValueError, TypeError, KeyError, OSError, yaml.YAMLError,
                subprocess.SubprocessError) as error:
            self.respond(400, json.dumps({"error": str(error)}, ensure_ascii=False).encode(),
                         "application/json; charset=utf-8")


def main() -> None:
    """Serve a token-protected UI; shutdown stops the process owned by this server."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    server = TrainerServer((args.host, args.port), config.ROOT_PATH)
    print(f"Trainer: http://localhost:{server.server_port}/#token={server.token}", flush=True)
    print("Training continues after closing the browser. Stopping the server stops training.", flush=True)
    def interrupt(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupt)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.trainer.stop()
        finally:
            server.server_close()
