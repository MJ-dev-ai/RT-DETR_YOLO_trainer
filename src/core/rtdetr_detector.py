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
    """Own one RTv4 model, ONNX session, or TensorRT engine for sequential predictions."""

    def __init__(self, cfg=None) -> None:
        self.cfg = cfg if cfg is not None else build_predict_config()
        self.device = torch.device(self.cfg.device)

        options = self.cfg.yaml_cfg["predict"]
        self.imgsz = options["imgsz"]
        self.input_size = (self.imgsz, self.imgsz)
        self.conf_threshold = options["conf_threshold"]
        self.names = options["names"]
        self.model_type = self.cfg.yaml_cfg.get("model_type", "rtdetr")
        if self.model_type == "rtdetr":
            # Weights and eval mode are already set by build_predict_config().
            self.model = self.cfg.model.to(self.device)
            self.postprocessor = self.cfg.postprocessor.to(self.device)
        elif self.model_type == "onnx":
            self._load_onnx()
        elif self.model_type == "tensorrt":
            self._load_tensorrt()
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
        self.transform = v2.Compose([
            v2.Resize(self.input_size),
            v2.ToImage(),
            v2.ToDtype(torch.float32, scale=True)
        ])

    def _set_input_shape(self, shape) -> None:
        """Use the exported model's fixed RGB NCHW shape for preprocessing/batching."""
        if (len(shape) != 4 or any(not isinstance(v, int) or v <= 0 for v in shape)
                or shape[1] != 3):
            raise ValueError(f"Prediction requires a fixed RGB NCHW input: {shape}")
        self.input_shape = tuple(shape)
        self.input_size = self.input_shape[2:]

    def _load_onnx(self) -> None:
        # Optional backend: importing Detector for RTv4 must not require ONNX Runtime.
        import onnxruntime as ort

        if self.device.type == "cpu":
            providers = ["CPUExecutionProvider"]
        elif self.device.type == "cuda":
            providers = [
                ("CUDAExecutionProvider", {"device_id": self.device.index or 0}),
                "CPUExecutionProvider",
            ]
        else:
            raise ValueError(f"Unsupported ONNX device: {self.device}")
        self.session = ort.InferenceSession(self.cfg.yaml_cfg["weights"], providers=providers)
        inputs = self.session.get_inputs()
        if len(inputs) != 1 or {v.name for v in self.session.get_outputs()} != {
            "labels", "boxes", "scores",
        }:
            raise ValueError("Expected one ONNX image input and labels/boxes/scores outputs")
        self._set_input_shape(inputs[0].shape)
        self.input_name = inputs[0].name
        types = {"tensor(float)": np.float32, "tensor(float16)": np.float16}
        if inputs[0].type not in types:
            raise ValueError(f"Unsupported ONNX image dtype: {inputs[0].type}")
        self.input_dtype = types[inputs[0].type]

    def _load_tensorrt(self) -> None:
        """Load TensorRT 10+ state once; buffers and context belong to this detector.

        WARNING: Use a compatible GPU/TensorRT environment. Rebuild the engine
        on the target machine if its hardware or runtime is incompatible.
        """
        # Keep TensorRT optional for the RTv4 and ONNX backends.
        import tensorrt as trt

        if self.device.type != "cuda":
            raise ValueError("TensorRT prediction requires a CUDA device")
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is unavailable for TensorRT prediction")
        with torch.cuda.device(self.device):
            self.trt_logger = trt.Logger(trt.Logger.WARNING)
            self.runtime = trt.Runtime(self.trt_logger)
            engine_path = Path(self.cfg.yaml_cfg["weights"])
            self.engine = self.runtime.deserialize_cuda_engine(engine_path.read_bytes())
            if self.engine is None:
                raise RuntimeError(f"Failed to deserialize TensorRT engine: {engine_path}")
            self.context = self.engine.create_execution_context()
            if self.context is None:
                raise RuntimeError(f"Failed to create TensorRT context: {engine_path}")
            names = [self.engine.get_tensor_name(i) for i in range(self.engine.num_io_tensors)]
            inputs = [name for name in names
                      if self.engine.get_tensor_mode(name) == trt.TensorIOMode.INPUT]
            outputs = [name for name in names if name not in inputs]
            if len(inputs) != 1 or set(outputs) != {"labels", "boxes", "scores"}:
                raise ValueError("Expected one TensorRT image input and labels/boxes/scores outputs")
            self.input_name = inputs[0]
            self._set_input_shape(tuple(self.engine.get_tensor_shape(self.input_name)))
            self.buffers = {}
            for name in names:
                shape = tuple(self.context.get_tensor_shape(name))
                if any(size <= 0 for size in shape):
                    raise ValueError(f"TensorRT tensor {name} has unresolved shape: {shape}")
                if (self.engine.get_tensor_location(name) != trt.TensorLocation.DEVICE
                        or self.engine.get_tensor_format(name) != trt.TensorFormat.LINEAR):
                    raise ValueError(f"TensorRT tensor {name} requires linear device storage")
                dtype = torch.from_numpy(
                    np.empty((), dtype=trt.nptype(self.engine.get_tensor_dtype(name)))
                ).dtype
                self.buffers[name] = torch.empty(shape, dtype=dtype, device=self.device)
                if not self.context.set_tensor_address(name, self.buffers[name].data_ptr()):
                    raise RuntimeError(f"Failed to bind TensorRT tensor: {name}")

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
        """Return labels/scores and normalized xyxy boxes, without score filtering.

        Tensor sources must already be preprocessed NCHW; image sources are resized.
        """
        tensor = self.convert_to_tensor(source)
        if self.model_type != "rtdetr":
            return self._predict_deployed(tensor)

        height, width = tensor.shape[-2:]
        image_sizes = torch.tensor([[width, height]] * tensor.shape[0], device=self.device)

        with torch.inference_mode():
            outputs = self.model(tensor.to(self.device))
            results = self.postprocessor(outputs, image_sizes)

        for result, size in zip(results, image_sizes):
            boxes = result["boxes"]
            result["boxes"] = boxes / size.repeat(2).to(boxes)
        
        return [{key: value.detach().cpu().numpy() for key, value in result.items()} for result in results]

    def _predict_deployed(self, tensor: torch.Tensor) -> list[dict[str, np.ndarray]]:
        """Split/pad fixed batches and normalize the deployed postprocessor output."""
        if (tensor.ndim != 4 or tensor.shape[0] <= 0
                or tuple(tensor.shape[1:]) != self.input_shape[1:]):
            raise ValueError(f"Expected [N, {self.input_shape[1:]}], got {tuple(tensor.shape)}")
        batch = self.input_shape[0]
        height, width = self.input_size
        results = []
        for start in range(0, tensor.shape[0], batch):
            images = tensor[start:start + batch].detach()
            count = images.shape[0]
            if self.model_type == "onnx":
                inputs = np.ascontiguousarray(images.cpu().numpy(), dtype=self.input_dtype)
                if count < batch:
                    inputs = np.concatenate([
                        inputs, np.repeat(inputs[-1:], batch - count, axis=0),
                    ], axis=0)
                labels, boxes, scores = self.session.run(
                    ["labels", "boxes", "scores"], {self.input_name: inputs},
                )
            else:
                with torch.cuda.device(self.device), torch.inference_mode():
                    stream = torch.cuda.current_stream(self.device)
                    try:
                        inputs = self.buffers[self.input_name]
                        inputs[:count].copy_(images)
                        if count < batch:
                            inputs[count:].copy_(inputs[count - 1:count].expand(
                                batch - count, -1, -1, -1,
                            ))
                        if not self.context.execute_async_v3(stream.cuda_stream):
                            raise RuntimeError("TensorRT prediction failed")
                    finally:
                        stream.synchronize()
                    labels, boxes, scores = [
                        self.buffers[name][:count].cpu().numpy()
                        for name in ("labels", "boxes", "scores")
                    ]
            scale = np.array([width, height, width, height], dtype=boxes.dtype)
            for i in range(count):
                results.append({
                    "labels": labels[i].astype(np.int64, copy=True),
                    "boxes": boxes[i] / scale,
                    "scores": scores[i].copy(),
                })
        return results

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
    parser.add_argument("--model-type", choices=("rtdetr", "onnx", "tensorrt"), default="rtdetr")
    args = parser.parse_args()
    cfg = build_predict_config(args.params, args.dataset, model_type=args.model_type)
    detector = Detector(cfg)
    sources = json.loads(Path(args.sources).read_text(encoding="utf-8"))
    output = Path(cfg.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    failed = False
    with (output / "predictions.jsonl").open("w", encoding="utf-8") as stream, RunProgress(
        sources, desc="Predict", unit="image", console_file=cfg.console_file,
    ) as progress:
        for index, source in enumerate(progress):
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
