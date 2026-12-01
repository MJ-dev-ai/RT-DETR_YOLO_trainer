"""Build per-run training YAML files independently of the UI."""
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

from config import config


@dataclass
class TrainOptions:
    """Values collected by a UI; paths are resolved on the execution computer."""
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
class TrainingRun:
    """Saved run inputs and output paths; contains no UI or live process state."""
    params_path: Path
    dataset_path: Path
    console_path: Path
    metrics_path: Path
    epochs: int


def prepare_training(options: TrainOptions) -> TrainingRun:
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
    if options.weight_mode not in (0, 1, 2):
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
    params["weights"].update(download=False, resume=mode == 2)
    if mode == 2:
        if options.weights is None or not options.weights.is_file():
            raise ValueError("재개할 체크포인트 파일을 선택하세요")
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
    run_name = (options.run_name.strip()
                or datetime.now().strftime("run_%Y%m%d_%H%M%S_%f"))
    if (Path(run_name).name != run_name or run_name in (".", "..")
            or any(c in run_name for c in '<>:"/\\|?*')):
        raise ValueError("Run 이름은 경로 구분자 없는 폴더명이어야 합니다")
    runs = options.runs.strip()
    logs = options.logs.strip()
    if not runs or not logs:
        raise ValueError("Run과 log 저장 경로를 입력하세요")
    run_dir = (config.ROOT_PATH / runs / run_name).resolve()
    log_dir = (config.ROOT_PATH / logs / run_name).resolve()
    params["output"].update(run_name=run_name,
                            runs=str(run_dir.parent), logs=str(log_dir.parent))
    console_path = run_dir / "train_console.log"
    metrics_path = log_dir / "metrics.jsonl"
    params["logging"].update(console_file=str(console_path),
                             metrics_file=str(metrics_path))
    run_dir.mkdir(parents=True, exist_ok=False)
    log_dir.mkdir(parents=True, exist_ok=True)
    params_path, dataset_path = run_dir / "params.yml", run_dir / "dataset.yml"
    for path, values in ((params_path, params), (dataset_path, dataset)):
        path.write_text(yaml.safe_dump(values, allow_unicode=True,
                                        sort_keys=False), encoding="utf-8")
    return TrainingRun(params_path, dataset_path, console_path, metrics_path, epochs)

