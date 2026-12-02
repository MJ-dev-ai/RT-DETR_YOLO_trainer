"""Prepare training inputs and save isolated YAML files shared by all run modes."""
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

from config import config


@dataclass
class TrainOptions:
    """UI values; paths are resolved on the execution computer.

    Weight modes: 0 scratch, 1 unsupported download, 2 resume, 3 fine-tune.
    """
    dataset: Path
    class_names: list[str]
    annotations: dict[str, Path]
    backbone: str
    teacher: str
    weight_mode: int
    weights: Path | None
    device: str
    seed: int
    epochs: int
    image_size: int
    amp: bool
    ema: bool
    batch_size: int
    workers: int
    optimizer: str
    lr: float
    backbone_lr: float
    weight_decay: float
    scheduler: str
    warmup: int
    augmentation: bool
    run_name: str
    runs: str
    logs: str


@dataclass(frozen=True)
class RunConfig:
    """Saved run inputs and output paths; contains no UI or live process state."""
    params_path: Path
    dataset_path: Path
    console_path: Path
    metrics_path: Path
    epochs: int


def inspect_dataset(root: Path) -> tuple[list[str], dict[str, Path]]:
    """Read class names and populated COCO splits without modifying the dataset."""
    images, labels = root / "images", root / "labels"
    if not images.is_dir() or not labels.is_dir():
        raise ValueError("The dataset must contain images and labels folders")
    splits = [split for split in ("train", "val", "test")
              if (images / split).is_dir() and (labels / split).is_dir()
              and any(p.is_file() for p in (images / split).iterdir())
              and any(p.is_file() for p in (labels / split).iterdir())]
    if not splits:
        raise ValueError("No populated matching image/label splits found")
    source = next((root / name for name in ("data.yaml", "data.yml")
                   if (root / name).is_file()), None)
    if source is None:
        raise ValueError("The dataset must contain data.yaml or data.yml")
    data = yaml.safe_load(source.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("Dataset YAML must be a mapping")
    names = data.get("names")
    if isinstance(names, dict):
        if (any(type(key) is not int for key in names)
                or sorted(names) != list(range(len(names)))):
            raise ValueError("Class IDs must be consecutive integers starting at zero")
        names = [names[key] for key in sorted(names)]
    if (not isinstance(names, list) or not names
            or any(not isinstance(name, str) or not name.strip() for name in names)):
        raise ValueError("A nonempty list of class names is required")
    annotations = {split: root / "annotations" / f"instances_{split}.json"
                   for split in splits}
    missing = [path.name for path in annotations.values() if not path.is_file()]
    if missing:
        raise ValueError(f"Missing annotations: {', '.join(missing)}")
    return names, annotations


def read_predict_names(source: Path) -> list[str]:
    """Read class metadata only; no dataset directories or annotations are needed."""
    data = yaml.safe_load(source.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("Class YAML must be a mapping")
    names = data.get("names")
    if isinstance(names, dict):
        if (any(type(key) is not int for key in names)
                or sorted(names) != list(range(len(names)))):
            raise ValueError("Class IDs must be consecutive integers starting at zero")
        names = [names[key] for key in sorted(names)]
    if (not isinstance(names, list) or not names
            or any(not isinstance(name, str) or not name.strip() for name in names)):
        raise ValueError("A nonempty list of class names is required")
    for key in ("nc", "num_classes"):
        if key in data and (type(data[key]) is not int or data[key] != len(names)):
            raise ValueError(f"{key} must match the number of names")
    return names


def prepare_output_root(root: Path) -> Path:
    """Create the common logs/runs tree for all modes, preserving existing files."""
    root = root.resolve()
    for parent in (config.LOGS_FOLDER, config.RUNS_FOLDER):
        for mode in ("train", "eval", "predict"):
            (root / parent / mode).mkdir(parents=True, exist_ok=True)
    return root


def prepare_training(options: TrainOptions) -> RunConfig:
    """Save independent per-run YAML files using the existing desktop path rules.

    Source configs are never modified. Existing run directories are rejected.
    Dataset annotations must already exist; this does not convert labels.
    """
    if not options.dataset.is_dir() or not options.class_names:
        raise ValueError("Select a valid dataset first")
    if not {"train", "val"}.issubset(options.annotations):
        raise ValueError("Training requires train and val splits")
    for split, path in options.annotations.items():
        if not path.is_file() or not (options.dataset / "images" / split).is_dir():
            raise ValueError(f"Missing dataset files for {split}")
    if options.weight_mode not in (0, 1, 2, 3):
        raise ValueError("Invalid weight mode")
    for name, value, minimum in (
        ("epochs", options.epochs, 1), ("image_size", options.image_size, 1),
        ("batch_size", options.batch_size, 1), ("workers", options.workers, 0),
    ):
        if type(value) is not int or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    with config.PARAMS_YAML_PATH.open(encoding="utf-8") as file:
        params = yaml.safe_load(file)
    with config.DATASET_YAML_PATH.open(encoding="utf-8") as file:
        dataset = yaml.safe_load(file)
    if not isinstance(params, dict) or not isinstance(dataset, dict):
        raise ValueError("기본 params/dataset YAML 형식이 잘못되었습니다")
    params["model"] = {"backbone": options.backbone,
                       "teacher": options.teacher}
    mode = options.weight_mode
    if mode == 1:
        raise ValueError("기본 가중치 자동 다운로드는 아직 연결되지 않았습니다")
    params["weights"].update(download=False, resume=mode == 2, tuning=mode == 3)
    if mode in (2, 3):
        if options.weights is None or not options.weights.is_file():
            raise ValueError("Select an existing checkpoint file")
        # Keep the teacher weights root; an absolute filename overrides it.
        params["weights"]["filename"] = str(options.weights.resolve())
    params["runtime"].update(device=options.device,
                             seed=options.seed)
    train = params["train"]
    train.update(epoches=options.epochs,
                 imgsz=options.image_size,
                 use_amp=options.amp,
                 use_ema=options.ema)
    train["loader"].update(total_batch_size=options.batch_size,
                           num_workers=options.workers)
    train["optimizer"].update(type=options.optimizer,
                             lr=options.lr,
                             backbone_lr=options.backbone_lr,
                             weight_decay=options.weight_decay)
    train["scheduler"].update(name=options.scheduler,
                             warmup_iter=options.warmup)
    dataset.update(root=str(options.dataset.resolve()),
                   names=dict(enumerate(options.class_names)),
                   num_classes=len(options.class_names))
    for split in ("train", "val", "test"):
        dataset[split] = ({"img_folder": f"images/{split}",
                           "ann_file": str(options.annotations[split].resolve())}
                          if split in options.annotations else None)
    augmentation = dataset["augmentation"]
    augmentation["enabled"] = options.augmentation
    # Short UI runs must not retain augmentation epochs beyond their length.
    epochs = train["epoches"]
    if "flat_epoch" in train["scheduler"]:
        train["scheduler"]["flat_epoch"] = min(
            train["scheduler"]["flat_epoch"], epochs - 1
        )
    schedule = augmentation.get("schedule", {})
    if "epoch" in schedule:
        schedule["epoch"] = [min(value, epochs) for value in schedule["epoch"]]
    mixup = augmentation.get("mixup", {})
    if "mixup_epochs" in mixup:
        mixup["mixup_epochs"] = [min(value, epochs) for value in mixup["mixup_epochs"]]
    params["output"].update(run_name=options.run_name, runs=options.runs, logs=options.logs)
    return save_run_config(params, dataset, "train")


def save_run_config(params: dict, dataset: dict, mode: str) -> RunConfig:
    """Save isolated run YAML and log paths; never overwrite an existing run."""
    if mode not in ("train", "eval", "predict"):
        raise ValueError("Unknown execution mode")
    output = params["output"] if mode == "train" else params[mode]["output"]
    run_name = ((output.get("run_name") or "").strip()
                or datetime.now().strftime(f"{mode}_%Y%m%d_%H%M%S_%f"))
    if (Path(run_name).name != run_name or run_name in (".", "..")
            or any(c in run_name for c in '<>:"/\\|?*')):
        raise ValueError("Run name must be a folder name")
    runs, logs = output["runs"].strip(), output["logs"].strip()
    if not runs or not logs:
        raise ValueError("Run and log directories are required")
    run_dir = (config.ROOT_PATH / runs / run_name).resolve()
    log_dir = (config.ROOT_PATH / logs / run_name).resolve()
    output.update(run_name=run_name, runs=str(run_dir.parent), logs=str(log_dir.parent))
    console_path = run_dir / f"{mode}_console.log"
    metrics_path = log_dir / "metrics.jsonl"
    params.setdefault("logging", {}).update(console_file=str(console_path),
                                           metrics_file=str(metrics_path))
    run_dir.mkdir(parents=True, exist_ok=False)
    log_dir.mkdir(parents=True, exist_ok=True)
    params_path, dataset_path = run_dir / "params.yml", run_dir / "dataset.yml"
    for path, values in ((params_path, params), (dataset_path, dataset)):
        path.write_text(yaml.safe_dump(values, allow_unicode=True, sort_keys=False),
                        encoding="utf-8")
    epochs = params["train"]["epoches"] if mode == "train" else 0
    return RunConfig(params_path, dataset_path, console_path, metrics_path, epochs)
