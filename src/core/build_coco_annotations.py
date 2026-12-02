import json
import math
from pathlib import Path
from typing import Any

from PIL import Image
import yaml

from config import config

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".gif")


def read_dataset_yaml(dataset_yaml: Path) -> dict[str, Any]:
    """Read dataset.yml; relative paths are resolved from the project root."""
    dataset_yaml = config.ROOT_PATH / dataset_yaml
    if not dataset_yaml.is_file():
        raise FileNotFoundError(f"Dataset YAML file not found: {dataset_yaml}")
    with dataset_yaml.open("r", encoding="utf-8-sig") as f:
        dataset_cfg = yaml.safe_load(f)
    if not isinstance(dataset_cfg, dict):
        raise ValueError(f"Expected a YAML mapping: {dataset_yaml}")
    return dataset_cfg


def _class_names(names: Any, source: str) -> list[str]:
    """Normalize class names with contiguous, zero-based category IDs."""
    if isinstance(names, dict):
        if set(names) != set(range(len(names))):
            raise ValueError(f"Class IDs must start at 0 and be contiguous: {source}")
        names = [names[index] for index in range(len(names))]
    if not isinstance(names, list) or not names or any(
        not isinstance(name, str) or not name.strip() for name in names
    ):
        raise ValueError(f"Expected nonempty class names: {source}")
    return names


def get_coco_annotations(cfg: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build COCO dictionaries keyed by split without writing files.

    Validate root/data.yaml against dataset.yml. Resolve split paths from root.
    Convert normalized YOLO detection boxes to original-image pixel xywh.
    Missing labels raise an error; empty label files represent no objects.
    """
    dataset_root = config.ROOT_PATH / cfg["root"]
    data_yaml = dataset_root / "data.yaml"
    if not data_yaml.is_file():
        raise FileNotFoundError(f"Dataset metadata file not found: {data_yaml}")
    with data_yaml.open("r", encoding="utf-8-sig") as f:
        metadata = yaml.safe_load(f)
    if not isinstance(metadata, dict):
        raise ValueError(f"Expected a YAML mapping: {data_yaml}")
    names = _class_names(metadata.get("names"), str(data_yaml))
    if metadata.get("nc", len(names)) != len(names):
        raise ValueError(f"nc does not match the number of classes: {data_yaml}")
    if "names" in cfg and _class_names(cfg["names"], "dataset.yml") != names:
        raise ValueError("Class names differ between dataset.yml and data.yaml")
    if cfg.get("num_classes", len(names)) != len(names):
        raise ValueError("dataset.yml num_classes does not match data.yaml names")

    results = {}
    for split in ("train", "val", "test"):
        split_cfg = cfg.get(split)
        if split_cfg is None:
            continue
        image_folder = dataset_root / split_cfg["img_folder"]
        label_folder = dataset_root / split_cfg["lbl_folder"]
        for folder in (image_folder, label_folder):
            if not folder.is_dir():
                continue
        coco = {
            "images": [],
            "annotations": [],
            "categories": [
                {"id": index, "name": name} for index, name in enumerate(names)
            ],
        }
        image_paths = sorted(
            path for path in image_folder.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        )
        for image_id, image_path in enumerate(image_paths, start=1):
            relative_path = image_path.relative_to(image_folder)
            label_path = label_folder / relative_path.with_suffix(".txt")
            if not label_path.is_file():
                raise FileNotFoundError(f"Label file not found: {label_path}")
            with Image.open(image_path) as image:
                width, height = image.size
            coco["images"].append({
                "id": image_id,
                "file_name": relative_path.as_posix(),
                "width": width,
                "height": height,
            })
            with label_path.open("r", encoding="utf-8-sig") as f:
                for line_number, line in enumerate(f, start=1):
                    parts = line.split()
                    if not parts:
                        continue
                    location = f"{label_path}:{line_number}"
                    if len(parts) != 5:
                        raise ValueError(f"Expected class_id cx cy width height: {location}")
                    class_id = int(parts[0])
                    cx, cy, bw, bh = map(float, parts[1:])

                    if not 0 <= class_id < len(names):
                        raise ValueError(f"Unknown class ID {class_id}: {location}")
                    if (
                        not all(math.isfinite(v) and 0 <= v <= 1 for v in (cx, cy, bw, bh))
                        or bw == 0 or bh == 0
                    ):
                        raise ValueError(f"Invalid normalized bounding box: {location}")
                    
                    bbox = [(cx - bw / 2) * width, (cy - bh / 2) * height, bw * width, bh * height]
                    coco["annotations"].append({
                        "id": len(coco["annotations"]) + 1,
                        "image_id": image_id,
                        "category_id": class_id,
                        "bbox": bbox,
                        "area": bbox[2] * bbox[3],
                        "iscrowd": 0,
                    })
        results[split] = coco
    return results


def build_coco_annotations(dataset_yaml: Path) -> dict[str, Path]:
    """Validate all splits, then write ann_file JSONs, replacing existing files.

    Return output paths keyed by split. Images and labels are read only.
    """
    cfg = read_dataset_yaml(dataset_yaml)
    annotations = get_coco_annotations(cfg)
    dataset_root = config.ROOT_PATH / cfg["root"]
    output_paths = {
        split: dataset_root / cfg[split]["ann_file"] for split in annotations
    }
    for split, output_path in output_paths.items():
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(annotations[split], f, ensure_ascii=False, indent=2, allow_nan=False)
    return output_paths

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Build COCO annotations from YOLO labels and dataset.yml"
    )
    parser.add_argument(
        "--dataset", type=Path, default=config.DATASET_YAML_PATH,
        help="Path to dataset.yml (default: %(default)s)"
    )
    args = parser.parse_args()
    build_coco_annotations(args.dataset)