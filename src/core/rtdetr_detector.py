import argparse
import json
import os
import time

from externals.rtdetrv4.engine.misc.progress import RunProgress
import torch
import numpy as np
from PIL import Image
from pathlib import Path
import cv2
from src.core.build_config import build_predict_config
from torchvision.transforms import v2
from typing import Any

COLOR_PALETTE = [
    (0, 165, 255),    # Orange
    (255, 180, 0),    # Cyan
    (60, 60, 230),    # Red
    (80, 200, 80),    # Green
    (220, 80, 180),   # Purple
    (40, 220, 240),   # Yellow
    (220, 100, 60),   # Blue
    (180, 80, 240),   # Pink
    (100, 200, 220),  # Sand
    (200, 200, 60),   # Teal
    (40, 100, 200),
    (180, 140, 60),
    (100, 60, 180),
    (60, 160, 120),
    (200, 120, 220),
    (120, 220, 160),
    (160, 100, 240),
    (240, 160, 100),
    (80, 180, 240),
    (240, 100, 160),
    (140, 200, 80),
    (180, 60, 120),
    (60, 140, 240),
    (220, 180, 140),
    (140, 80, 220),
    (80, 220, 200),
    (200, 80, 80),
    (120, 160, 220),
    (160, 220, 120),
    (220, 120, 160),
]

class Detector:
    """Own the trained model and postprocessor prepared by the config builder."""

    def __init__(self, cfg=None) -> None:
        self.cfg = cfg if cfg is not None else build_predict_config()
        self.device = torch.device(self.cfg.device)

        # Weights and eval mode are already set by build_predict_config().
        self.model = self.cfg.model.to(self.device)
        self.postprocessor = self.cfg.postprocessor.to(self.device)

        options = self.cfg.yaml_cfg["predict"]
        self.imgsz = options["imgsz"]
        self.conf_threshold = options["conf_threshold"]
        self.names = options["names"]
        self.transform = v2.Compose([
            v2.Resize((self.imgsz, self.imgsz)),
            v2.ToImage(),
            v2.ToDtype(torch.float32, scale=True)
        ])

    def convert_to_tensor(self, source: Any) -> torch.Tensor:
        if isinstance(source, torch.Tensor):
            tensor = source
        else:
            if isinstance(source, np.ndarray):
                image = Image.fromarray(source[..., ::-1])
            elif isinstance(source, Image.Image):
                image = source.convert("RGB")
            elif isinstance(source, (str, Path)):
                with Image.open(source) as opened:
                    image = opened.convert("RGB")
            else:
                raise TypeError(f"Unsupported source type: {type(source).__name__}")

            tensor = self.transform(image).unsqueeze(0)

        return tensor

    def predict(self, source: Any) -> list[dict[str, np.ndarray]]:
        tensor = self.convert_to_tensor(source)
        
        image_sizes = torch.tensor([tensor.shape[-2:]] * tensor.shape[0], device=self.device)

        with torch.inference_mode():
            outputs = self.model(tensor.to(self.device))
            results = self.postprocessor(outputs, image_sizes)

        for result, size in zip(results, image_sizes):
            boxes = result["boxes"]
            result["boxes"] = boxes / size[[1, 0, 1, 0]].to(boxes)
        
        return [{key: value.detach().cpu().numpy() for key, value in result.items()} for result in results]

    def predict_many(self, sources) -> list[list[dict[str, np.ndarray]]]:
        """Predict a sequence of images and save its completed progress line."""
        results = []
        with RunProgress(sources, desc="Predict", unit="image",
                         console_file=self.cfg.console_file) as progress:
            for source in progress:
                results.append(self.predict(source))
        return results

    def make_overlay(self, source: Any, result: dict[str, np.ndarray]) -> np.ndarray:
        if isinstance(source, np.ndarray):
            overlay = source.copy()
        elif isinstance(source, Image.Image):
            overlay = np.array(source.convert("RGB"))[..., ::-1].copy()
        elif isinstance(source, (str, Path)):
            with Image.open(source) as opened:
                overlay = np.array(opened.convert("RGB"))[..., ::-1].copy()

        else:
            raise TypeError(f"Unsupported source type: {type(source).__name__}")

        height, width = overlay.shape[:2]
        boxes = result["boxes"]
        scores = result["scores"]
        labels = result["labels"]
        boxes = boxes * np.array([width, height, width, height])

        for label, score, box in zip(labels, scores, boxes):
            if score < self.conf_threshold:
                continue
            x1, y1, x2, y2 = np.rint(box).astype(int)
            x1, x2 = np.clip([x1, x2], 0, width - 1)
            y1, y2 = np.clip([y1, y2], 0, height - 1)

            label = int(label)
            name = self.names.get(label, str(label)) if isinstance(self.names, dict) else self.names[label]
            color = COLOR_PALETTE[label % len(COLOR_PALETTE)]

            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 2)
            cv2.putText(overlay, f"{label}: {name} {score:.2f}", (x1, max(y1 - 5, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)

        return overlay


if __name__ == "__main__":
    if os.name != "nt":
        os.setsid()
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--sources", required=True)
    args = parser.parse_args()
    cfg = build_predict_config(args.params, args.dataset)
    detector = Detector(cfg)
    sources = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    output = Path(cfg.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    failed = False
    with (output / "predictions.jsonl").open("w", encoding="utf-8") as stream:
        for index, source in enumerate(sources):
            record = {"source": source, "index": index}
            try:
                started = time.perf_counter()
                result = detector.predict(source)[0]
                elapsed_ms = (time.perf_counter() - started) * 1000
                keep = result["scores"] >= detector.conf_threshold
                result = {key: values[keep] for key, values in result.items()}
                overlay = detector.make_overlay(source, result)
                height, width = overlay.shape[:2]
                overlay_path = output / f"{index:06d}_{Path(source).stem}.png"
                Image.fromarray(overlay[..., ::-1]).save(overlay_path)
                record.update(
                    overlay=str(overlay_path), width=width, height=height,
                    elapsed_ms=elapsed_ms, labels=result["labels"].tolist(),
                    scores=result["scores"].tolist(),
                    boxes=(result["boxes"] * np.array([width, height, width, height])).tolist(),
                )
            except Exception as error:
                failed = True
                record["error"] = str(error)
            line = json.dumps(record, ensure_ascii=False, allow_nan=False)
            stream.write(line + "\n")
            stream.flush()
            print("PREDICTION_RESULT " + line, flush=True)
    raise SystemExit(1 if failed else 0)
