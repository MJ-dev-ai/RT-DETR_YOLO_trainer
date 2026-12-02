from datetime import datetime
from pathlib import Path

import torch
import yaml

from config import config
from externals.rtdetrv4.engine.core import yaml_config, yaml_utils

ROOT_PATH = config.ROOT_PATH

def build_train_config(
    params_path: str | Path | None = None,
    dataset_path: str | Path | None = None,
) -> yaml_config.YAMLConfig:
    """Merge explicit user YAML values into defaults; retain omitted settings."""
    dataset = read_yml(dataset_path or config.DATASET_YAML_PATH)
    dataset_root = config.ROOT_PATH / (dataset.get("root") or ".")
    result = yaml_utils.load_config(str(config.DEFAULT_CONFIG_PATH), {})
    params = read_yml(params_path or config.PARAMS_YAML_PATH)

    model = params.get("model", {})
    if "backbone" in model:
        folder = config.RTDETR_PATH / "configs/defaults/backbones"
        catalog = read_yml(folder / "index.yml")["presets"]
        name = model["backbone"]
        if name not in catalog:
            raise ValueError(f"Unknown backbone: {name}")
        preset = yaml_utils.load_config(str(folder / catalog[name]["config"]), {})
        yaml_utils.merge_dict(result, preset)
    folder = config.RTDETR_PATH / "configs/defaults/teachers"
    catalog = read_yml(folder / "index.yml")
    name = model.get("teacher", catalog["default"])
    if name not in catalog["presets"]:
        raise ValueError(f"Unknown teacher: {name}. Choices: {list(catalog['presets'])}")
    teacher = catalog["presets"][name]
    preset = yaml_utils.load_config(str(folder / teacher["config"]), {})
    yaml_utils.merge_dict(result, preset)
    # Internal teacher preset paths are relative to the RT-DETR root.
    result["teacher_model"]["dinov3_repo_path"] = str(
        (config.RTDETR_PATH / result["teacher_model"]["dinov3_repo_path"]).resolve()
    )
    result["teacher_model"]["dinov3_weights_path"] = str(
        (config.TEACHER_WEIGHTS_PATH / teacher["filename"]).resolve()
    )

    for split, key in (("train", "train_dataloader"), ("val", "val_dataloader")):
        for field in ("img_folder", "ann_file"):
            if field in dataset.get(split, {}):
                result[key]["dataset"][field] = str(dataset_root / dataset[split][field])
    if "names" in dataset:
        if not dataset["names"]:
            raise ValueError("Dataset names must not be empty")
        result["num_classes"] = dataset.get("num_classes", len(dataset["names"]))
        if result["num_classes"] != len(dataset["names"]):
            raise ValueError("num_classes must match the number of names")
        result["remap_mscoco_category"] = False

    train = params.get("train", {})
    for key in ("epoches", "use_amp", "use_ema", "clip_max_norm"):
        if key in train:
            result[key] = train[key]
    if result["epoches"] <= 0:
        raise ValueError("epochs must be positive")
    result["scaler"]["enabled"] = result["use_amp"]
    for section, key in ((train, "train_dataloader"),
                         (params.get("eval", {}), "val_dataloader")):
        loader = result[key]
        for field in ("total_batch_size", "num_workers"):
            if field in section.get("loader", {}):
                loader[field] = section["loader"][field]
        if loader["total_batch_size"] <= 0 or loader["num_workers"] < 0:
            raise ValueError("Invalid batch size or workers")
        if "imgsz" in section:
            size = section["imgsz"]
            if size <= 0:
                raise ValueError("imgsz must be positive")
            for op in loader["dataset"]["transforms"]["ops"]:
                if op["type"] == "Resize":
                    op["size"] = [size, size]
            loader["collate_fn"]["base_size"] = size
    eval_size = params.get("eval", {}).get("imgsz", train.get("imgsz"))
    if eval_size is not None:
        result["eval_spatial_size"] = [eval_size, eval_size]

    optimizer = train.get("optimizer", {})
    for key, value in optimizer.items():
        if key == "backbone_lr":
            for group in result["optimizer"]["params"]:
                if "backbone" in group["params"]:
                    group["lr"] = value
        else:
            result["optimizer"][key] = value
    scheduler = train.get("scheduler", {})
    if scheduler.get("name") == "cosine":
        result.update(lrsheduler="flatcosine", flat_epoch=0, no_aug_epoch=0)
    elif "name" in scheduler:
        raise ValueError(f"Unsupported scheduler: {scheduler['name']}")
    if "flat_epoch" in scheduler:
        flat_epoch = scheduler["flat_epoch"]
        if (type(flat_epoch) is not int
                or not 0 <= flat_epoch < result["epoches"]):
            raise ValueError("flat_epoch must be an integer in [0, epoches)")
        result["flat_epoch"] = flat_epoch
    if "warmup_iter" in scheduler:
        result["warmup_iter"] = scheduler["warmup_iter"]
    if "checkpoint_freq" in train.get("checkpoint", {}):
        result["checkpoint_freq"] = train["checkpoint"]["checkpoint_freq"]
    result.update(params.get("runtime", {}))

    augmentation = dataset.get("augmentation", {})
    transforms = result["train_dataloader"]["dataset"]["transforms"]
    collate = result["train_dataloader"]["collate_fn"]
    if augmentation.get("enabled", True):
        schedule = augmentation.get("schedule", {})
        if "epoch" in schedule:
            epochs = schedule["epoch"]
            if (not isinstance(epochs, list) or len(epochs) != 3
                    or any(type(epoch) is not int for epoch in epochs)
                    or not 0 <= epochs[0] <= epochs[1] <= epochs[2] <= result["epoches"]):
                raise ValueError("Invalid augmentation epoch schedule")
            transforms["policy"]["epoch"] = epochs
        names = {"horizontal_flip": "RandomHorizontalFlip", "color": "RandomPhotometricDistort",
                 "mosaic": "Mosaic", "zoom_out": "RandomZoomOut", "crop": "RandomIoUCrop"}
        for name, op_type in names.items():
            options = augmentation.get(name, {})
            for op in transforms["ops"]:
                if op["type"] != op_type:
                    continue
                for key, value in options.items():
                    if key in ("p", "probability") and not 0 <= value <= 1:
                        raise ValueError(f"Invalid probability: {name}")
                    op[key] = value
        if "mosaic_prob" in augmentation:
            transforms["mosaic_prob"] = augmentation["mosaic_prob"]
        mixup = augmentation.get("mixup", {})
        if "mixup_prob" in mixup:
            collate["mixup_prob"] = mixup["mixup_prob"]
        if "mixup_epochs" in mixup:
            collate["mixup_epochs"] = mixup["mixup_epochs"]
        start, end = collate["mixup_epochs"]
        if not 0 <= start <= end <= result["epoches"] or not 0 <= collate["mixup_prob"] <= 1:
            raise ValueError("Invalid MixUp settings")
        multiscale = augmentation.get("multiscale", {})
        if multiscale.get("enabled", False):
            collate["base_size_repeat"] = multiscale["base_size_repeat"]
            collate["stop_epoch"] = multiscale["end_epoch"]
        elif "enabled" in multiscale:
            collate["base_size_repeat"] = None
    else:
        random_ops = {"Mosaic", "RandomPhotometricDistort", "RandomZoomOut", "RandomIoUCrop", "RandomHorizontalFlip"}
        transforms["ops"] = [op for op in transforms["ops"] if op["type"] not in random_ops]
        transforms["policy"] = {"name": "default"}
        collate.update(mixup_prob=0.0, base_size_repeat=None)

    weights = params.get("weights", {}).copy()
    download, resume = weights.get("download", False), weights.get("resume", False)
    tuning = weights.get("tuning", False)
    if any(type(value) is not bool for value in (download, resume, tuning)):
        raise ValueError("Weight mode flags must be booleans")
    if sum((download, resume, tuning)) > 1:
        raise ValueError("download, resume and tuning are mutually exclusive")
    result.update(tuning=None, resume=None)
    if download or resume or tuning:
        checkpoint = config.ROOT_PATH / weights["root"] / weights["filename"]
        result["resume" if resume else "tuning"] = str(checkpoint)
    backbone = result["RTv4"]["backbone"]
    if "local_model_dir" in result[backbone]:
        # Native backbone loaders concatenate filenames to this directory.
        directory = config.RTDETR_PATH / result[backbone]["local_model_dir"]
        result[backbone]["local_model_dir"] = directory.resolve().as_posix() + "/"
    if "pretrained" in result[backbone]:
        result[backbone]["pretrained"] = False

    output = params.get("output", {})
    run_name = output.get("run_name") or datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    if Path(run_name).name != run_name or run_name in (".", ".."):
        raise ValueError("run_name must be a folder name")
    result["output_dir"] = str(config.ROOT_PATH / output.get("runs", "runs") / run_name)
    tensorboard = output.get("tensorboard")
    result["summary_dir"] = str(config.ROOT_PATH / tensorboard / run_name) if tensorboard else None
    logging = params.get("logging", {})
    if "print_freq" in logging:
        result["print_freq"] = logging["print_freq"]
    # Execution code owns downloads, console/metrics writers and standalone test evaluation.
    result["execution"] = {"weights": weights, "run_name": run_name,
                           "log_dir": str(config.ROOT_PATH / output.get("logs", "logs") / run_name),
                           "logging": logging, "test": dataset.get("test"), "dataset_root": str(dataset_root)}
    _set_log_paths(result, params)
    return yaml_config.YAMLConfig(str(config.DEFAULT_CONFIG_PATH), **result)


def build_eval_config(
    params_path: str | Path | None = None,
    dataset_path: str | Path | None = None,
    model_type: str = "rtdetr",
) -> yaml_config.YAMLConfig:
    """Build evaluation config with a selected path; load RTv4 weights only."""
    dataset = read_yml(dataset_path or config.DATASET_YAML_PATH)
    dataset_root = config.ROOT_PATH / (dataset.get("root") or ".")
    result = yaml_utils.load_config(str(config.DEFAULT_CONFIG_PATH), {})
    params = read_yml(params_path or config.PARAMS_YAML_PATH)
    evaluation = params["eval"]
    weights = _resolve_inference_weights(evaluation)
    result["eval"] = {**evaluation, "weights": weights}
    if model_type not in weights:
        raise ValueError(f"Unknown model type: {model_type}")
    checkpoint = weights[model_type]
    if not checkpoint:
        raise ValueError(f"Set eval.weights.{model_type} to the model path")

    if model_type == "rtdetr":
        folder = config.RTDETR_PATH / "configs/defaults/backbones"
        catalog = read_yml(folder / "index.yml")
        name = params.get("model", {}).get("backbone", catalog["default"])
        if name not in catalog["presets"]:
            raise ValueError(f"Unknown backbone: {name}")
        preset = yaml_utils.load_config(str(folder / catalog["presets"][name]["config"]), {})
        yaml_utils.merge_dict(result, preset)
        backbone = result["RTv4"]["backbone"]
        if "local_model_dir" in result[backbone]:
            # Native backbone loaders concatenate filenames to this directory.
            directory = config.RTDETR_PATH / result[backbone]["local_model_dir"]
            result[backbone]["local_model_dir"] = directory.resolve().as_posix() + "/"
        if "pretrained" in result[backbone]:
            result[backbone]["pretrained"] = False

    split = evaluation.get("split", "val")
    if split not in ("val", "test") or not dataset.get(split):
        raise ValueError(f"Evaluation split is not configured: {split}")
    loader = result["val_dataloader"]
    loader["dataset"]["img_folder"] = str(dataset_root / dataset[split]["img_folder"])
    loader["dataset"]["ann_file"] = str(dataset_root / dataset[split]["ann_file"])
    names = dataset["names"]
    if not names:
        raise ValueError("Dataset names must not be empty")
    result["num_classes"] = dataset.get("num_classes", len(names))
    if result["num_classes"] != len(names):
        raise ValueError("num_classes must match the number of names")
    result["remap_mscoco_category"] = False
    options = evaluation.get("loader", {})
    loader["total_batch_size"] = options.get("total_batch_size", loader["total_batch_size"])
    loader["num_workers"] = options.get("num_workers", loader["num_workers"])
    if loader["total_batch_size"] <= 0 or loader["num_workers"] < 0:
        raise ValueError("Invalid evaluation batch size or workers")
    size = evaluation.get("imgsz", result["eval_spatial_size"][0])
    if size <= 0:
        raise ValueError("Evaluation imgsz must be positive")
    result["eval_spatial_size"] = [size, size]
    for op in loader["dataset"]["transforms"]["ops"]:
        if op["type"] == "Resize":
            op["size"] = [size, size]
    loader["collate_fn"].update(base_size=size, base_size_repeat=None, mixup_prob=0.0)
    loader.update(shuffle=False, drop_last=False)
    result.update(params.get("runtime", {}))
    output = evaluation.get("output", {})
    run_name = output.get("run_name") or datetime.now().strftime("eval_%Y%m%d_%H%M%S_%f")
    if Path(run_name).name != run_name or run_name in (".", ".."):
        raise ValueError("run_name must be a folder name")
    result["execution"] = {
        "run_name": run_name,
        "log_dir": str(config.ROOT_PATH / output.get("logs", "output/eval/log/") / run_name),
    }
    result.update(
        weights=checkpoint, model_type=model_type,
        eval_weights=str(config.ROOT_PATH / checkpoint), resume=None, tuning=None,
        use_ema=False, use_amp=False, summary_dir=None,
        output_dir=str(config.ROOT_PATH / output.get("runs", "output/eval/run/") / run_name),
    )
    result["scaler"]["enabled"] = False
    result["teacher_model"] = None
    for key in ("val_conf_threshold", "val_match_iou_threshold"):
        value = evaluation.get(key, result.get(key, 0.5))
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not 0 <= value <= 1:
            raise ValueError(f"{key} must be between 0 and 1")
        result[key] = value
    _set_log_paths(result, params)
    cfg = yaml_config.YAMLConfig(str(config.DEFAULT_CONFIG_PATH), **result)
    cfg.weights = checkpoint
    if model_type == "rtdetr":
        _load_model_weights(cfg, Path(checkpoint))
    return cfg


def build_predict_config(
    params_path: str | Path | None = None,
    dataset_path: str | Path | None = None,
    model_type: str = "rtdetr",
) -> yaml_config.YAMLConfig:
    """Build prediction config with a selected path; load RTv4 weights only.

    The prediction runner applies confidence filtering after postprocessing.
    """
    result = yaml_utils.load_config(str(config.DEFAULT_CONFIG_PATH), {})
    params = read_yml(params_path or config.PARAMS_YAML_PATH)
    prediction = params["predict"]
    weights = _resolve_inference_weights(prediction)
    if model_type not in weights:
        raise ValueError(f"Unknown model type: {model_type}")
    checkpoint = weights[model_type]
    if not checkpoint:
        raise ValueError(f"Set predict.weights.{model_type} to the model path")
    size = prediction.get("imgsz", result["eval_spatial_size"][0])
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValueError("predict.imgsz must be a positive integer")
    threshold = prediction.get("conf_threshold", 0.5)
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
        raise ValueError("predict.conf_threshold must be between 0 and 1")

    if model_type == "rtdetr":
        folder = config.RTDETR_PATH / "configs/defaults/backbones"
        catalog = read_yml(folder / "index.yml")
        name = params.get("model", {}).get("backbone", catalog["default"])
        if name not in catalog["presets"]:
            raise ValueError(f"Unknown backbone: {name}")
        preset = yaml_utils.load_config(str(folder / catalog["presets"][name]["config"]), {})
        yaml_utils.merge_dict(result, preset)
        backbone = result["RTv4"]["backbone"]
        if "local_model_dir" in result[backbone]:
            # Native backbone loaders concatenate filenames to this directory.
            directory = config.RTDETR_PATH / result[backbone]["local_model_dir"]
            result[backbone]["local_model_dir"] = directory.resolve().as_posix() + "/"
        if "pretrained" in result[backbone]:
            result[backbone]["pretrained"] = False
    dataset = read_yml(dataset_path or config.DATASET_YAML_PATH)
    names = dataset["names"]
    if not names:
        raise ValueError("Dataset names must not be empty")
    result.update(params.get("runtime", {}))
    output = prediction.get("output", {})
    run_name = output.get("run_name") or datetime.now().strftime("predict_%Y%m%d_%H%M%S_%f")
    if Path(run_name).name != run_name or run_name in (".", ".."):
        raise ValueError("run_name must be a folder name")
    num_classes = dataset.get("num_classes", len(names))
    if num_classes != len(names):
        raise ValueError("num_classes must match the number of names")
    result.update(
        weights=checkpoint, model_type=model_type,
        num_classes=num_classes, remap_mscoco_category=False,
        eval_spatial_size=[size, size], resume=None, tuning=None,
        use_ema=False, use_amp=False, summary_dir=None,
        teacher_model=None,
        output_dir=str(config.ROOT_PATH / output.get("runs", "output/predict/run/") / run_name),
    )
    result["scaler"]["enabled"] = False
    result["predict"] = {
        "weights": weights, "imgsz": size,
        "conf_threshold": float(threshold), "names": names,
    }
    result["execution"] = {
        "run_name": run_name,
        "log_dir": str(config.ROOT_PATH / output.get("logs", "output/predict/log/") / run_name),
    }
    _set_log_paths(result, params)
    cfg = yaml_config.YAMLConfig(str(config.DEFAULT_CONFIG_PATH), **result)
    if model_type == "rtdetr":
        _load_model_weights(cfg, Path(checkpoint))
    return cfg


def _resolve_inference_weights(options: dict) -> dict[str, str | None]:
    """Resolve RTv4, ONNX, and TensorRT weight paths against the project root."""
    paths = options.get("weights") or {}
    if not isinstance(paths, dict):
        raise ValueError("weights must map rtdetr, onnx, and tensorrt to model paths")
    return {
        model_type: str((config.ROOT_PATH / paths[model_type]).resolve())
        if paths.get(model_type) else None
        for model_type in ("rtdetr", "onnx", "tensorrt")
    }


def _load_model_weights(cfg: yaml_config.YAMLConfig, path: Path) -> None:
    """Load strict model weights once, preferring EMA; retain no optimizer state."""
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    if not isinstance(checkpoint, dict):
        raise ValueError("Checkpoint must contain a model state dictionary")
    if isinstance(checkpoint.get("ema"), dict) and "module" in checkpoint["ema"]:
        state = checkpoint["ema"]["module"]
    elif "model" in checkpoint:
        state = checkpoint["model"]
    elif "state_dict" in checkpoint:
        state = checkpoint["state_dict"]
    else:
        state = checkpoint
    if not isinstance(state, dict):
        raise ValueError("Model weights must be a state dictionary")
    state = {key.removeprefix("module."): value for key, value in state.items()}
    cfg.model.load_state_dict(state, strict=True)
    cfg.model.eval()
    cfg.postprocessor.eval()
    cfg.loaded_weights_path = str(path)



def read_yml(path: str | Path) -> dict:
    """Read a YAML mapping; empty files produce an empty dictionary."""
    path = Path(path)
    with path.open(encoding="utf-8") as file:
        data = yaml.safe_load(file)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping: {path}")
    return data


def _set_log_paths(result: dict, params: dict) -> None:
    """Resolve optional log filenames without creating files during config building."""
    log_dir = Path(result["execution"]["log_dir"]).resolve()
    result["log_dir"] = str(log_dir)
    for key in ("console_file", "metrics_file"):
        filename = params.get("logging", {}).get(key)
        result[key] = str((log_dir / filename).resolve()) if filename else None
