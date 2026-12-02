import argparse
import json
import logging
import os
import random
from logging import Logger
from pathlib import Path

import numpy as np
import torch

from externals.rtdetrv4.engine.solver import DetSolver
from externals.rtdetrv4.engine.misc.progress import RunProgress
from src.core import build_config
from src.core.validator import save_validation_reports

def eval(logger: Logger, cfg=None, report_dir: Path | None = None) -> None:
    """Run solver validation once and optionally export its accumulated results."""
    try:
        if cfg is None:
            cfg = build_config.build_eval_config()

        random.seed(cfg.seed)
        np.random.seed(cfg.seed)
        torch.manual_seed(cfg.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(cfg.seed)

        # The builder has already loaded evaluation weights.
        solver = DetSolver(cfg)
        if report_dir is None:
            solver.val()
        else:
            predictions = {}
            metrics, evaluator = solver.val(report_predictions=predictions)
            save_validation_reports(evaluator, predictions, report_dir,
                                    cfg.val_conf_threshold, cfg.val_match_iou_threshold)
            (report_dir / "metrics.json").write_text(
                json.dumps(metrics, allow_nan=False), encoding="utf-8"
            )

    except Exception:
        logger.exception("An error occurred during evaluation.")
        raise

def eval_onnx(logger: Logger, cfg=None, report_dir: Path | None = None) -> None:
    """Evaluate fixed-shape ONNX detections, padding the last batch for inference.

    Accumulate original-image xyxy predictions and optionally save reports.
    """
    try:
        import onnxruntime as ort
        if cfg is None:
            cfg = build_config.build_eval_config(model_type="onnx")

        # The ONNX graph includes the deployed postprocessor.
        session = ort.InferenceSession(cfg.yaml_cfg["weights"], providers=["CUDAExecutionProvider", "CPUExecutionProvider"])
        input_shape = session.get_inputs()[0].shape
        batch, channel, height, width = input_shape[:4]
        if not all(isinstance(size, int) and size > 0 for size in input_shape):
            raise ValueError(f"ONNX evaluation requires a fixed input shape: {input_shape}")
        cfg.yaml_cfg["eval_spatial_size"] = [height, width]

        loader_cfg = cfg.yaml_cfg["val_dataloader"]
        for op in loader_cfg["dataset"]["transforms"]["ops"]:
            if op["type"] == "Resize":
                op["size"] = [height, width]

        loader_cfg["collate_fn"]["base_size"] = height
        loader_cfg["total_batch_size"] = batch
        loader_cfg["drop_last"] = False
        val_dataloader = cfg.val_dataloader

        evaluator = cfg.evaluator
        evaluator.cleanup()
        predictions = {}
        input_name = session.get_inputs()[0].name
        with RunProgress(
            val_dataloader, desc="ONNX Eval", unit="batch",
            console_file=cfg.console_file,
        ) as progress:
            for images, targets in progress:
                images_np = images.detach().cpu().contiguous().numpy()
                actual_batch = len(targets)
                if actual_batch < batch:
                    images_np = np.concatenate([
                        images_np,
                        np.repeat(images_np[-1:], batch - actual_batch, axis=0),
                    ], axis=0)
                labels, boxes, scores = session.run(
                    ["labels", "boxes", "scores"], {input_name: images_np},
                )
                results = {}
                for i, target in enumerate(targets):
                    # This project's CocoDetection stores orig_size as [width, height].
                    orig_w, orig_h = target["orig_size"].tolist()
                    scale = np.array(
                        [orig_w / width, orig_h / height] * 2, dtype=boxes.dtype,
                    )
                    image_id = int(target["image_id"].item())
                    results[image_id] = {
                        "labels": torch.from_numpy(labels[i]).long(),
                        "boxes": torch.from_numpy(boxes[i] * scale),
                        "scores": torch.from_numpy(scores[i]),
                    }
                evaluator.update(results)
                if report_dir is not None:
                    predictions.update(results)

        evaluator.synchronize_between_processes()
        evaluator.accumulate()
        evaluator.summarize()
        if report_dir is not None:
            save_validation_reports(
                evaluator, predictions, report_dir,
                cfg.val_conf_threshold, cfg.val_match_iou_threshold,
            )

    except Exception:
        logger.exception("An error occurred during evaluation.")
        raise


def eval_tensorrt(logger: Logger, cfg=None, report_dir: Path | None = None) -> None:
    """Evaluate a fixed-shape TensorRT 10+ engine with deployed postprocessing.

    Own the runtime, context and reusable CUDA buffers for this evaluation.
    Pad partial batches and report only real images in original xyxy coordinates.
    
    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    WARNING — TENSORRT ENGINE COMPATIBILITY
    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

    Run this function ONLY on the machine that built the TensorRT engine.

    Using the engine on a different GPU or with a different TensorRT version
    may cause deserialization or execution to fail.

    REBUILD THE ENGINE ON THE TARGET MACHINE BEFORE RUNNING THIS FUNCTION.
    !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    """
    try:
        # Keep the optional TensorRT dependency out of PyTorch/ONNX evaluation.
        import tensorrt as trt

        if cfg is None:
            cfg = build_config.build_eval_config(model_type="tensorrt")
        device = torch.device(cfg.device)
        if device.type != "cuda":
            raise ValueError("TensorRT evaluation requires a CUDA device in cfg.device")
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA is unavailable for TensorRT evaluation")

        with torch.cuda.device(device):
            trt_logger = trt.Logger(trt.Logger.WARNING)
            runtime = trt.Runtime(trt_logger)
            engine_path = Path(cfg.yaml_cfg["weights"])
            engine = runtime.deserialize_cuda_engine(engine_path.read_bytes())
            if engine is None:
                raise RuntimeError(f"Failed to deserialize TensorRT engine: {engine_path}")
            context = engine.create_execution_context()
            if context is None:
                raise RuntimeError(f"Failed to create TensorRT context: {engine_path}")

            names = [engine.get_tensor_name(i) for i in range(engine.num_io_tensors)]
            inputs = [name for name in names
                      if engine.get_tensor_mode(name) == trt.TensorIOMode.INPUT]
            outputs = [name for name in names if name not in inputs]
            if len(inputs) != 1 or set(outputs) != {"labels", "boxes", "scores"}:
                raise ValueError(
                    f"Expected one image input and labels/boxes/scores outputs; "
                    f"got inputs={inputs}, outputs={outputs}"
                )
            input_name = inputs[0]
            input_shape = tuple(engine.get_tensor_shape(input_name))
            if len(input_shape) != 4 or any(size <= 0 for size in input_shape):
                raise ValueError(f"TensorRT evaluation requires fixed NCHW: {input_shape}")
            batch, channel, height, width = input_shape

            buffers = {}
            for name in names:
                shape = tuple(context.get_tensor_shape(name))
                if any(size <= 0 for size in shape):
                    raise ValueError(f"TensorRT tensor {name} has unresolved shape: {shape}")
                if (engine.get_tensor_location(name) != trt.TensorLocation.DEVICE
                        or engine.get_tensor_format(name) != trt.TensorFormat.LINEAR):
                    raise ValueError(f"TensorRT tensor {name} requires linear device storage")
                dtype = torch.from_numpy(np.empty((), dtype=trt.nptype(engine.get_tensor_dtype(name)))).dtype
                buffers[name] = torch.empty(shape, dtype=dtype, device=device)
                if not context.set_tensor_address(name, buffers[name].data_ptr()):
                    raise RuntimeError(f"Failed to bind TensorRT tensor: {name}")

            cfg.yaml_cfg["eval_spatial_size"] = [height, width]
            loader_cfg = cfg.yaml_cfg["val_dataloader"]
            for op in loader_cfg["dataset"]["transforms"]["ops"]:
                if op["type"] == "Resize":
                    op["size"] = [height, width]
            loader_cfg["collate_fn"]["base_size"] = height
            loader_cfg["total_batch_size"] = batch
            loader_cfg["drop_last"] = False
            val_dataloader = cfg.val_dataloader

            evaluator = cfg.evaluator
            evaluator.cleanup()
            predictions = {}
            stream = torch.cuda.current_stream(device)
            try:
                with torch.inference_mode(), RunProgress(
                    val_dataloader, desc="TensorRT Eval", unit="batch",
                    console_file=cfg.console_file,
                ) as progress:
                    for images, targets in progress:
                        actual_batch = len(targets)
                        if (not 0 < actual_batch <= batch
                                or tuple(images.shape) != (actual_batch, channel, height, width)):
                            raise ValueError(f"Loader shape {tuple(images.shape)} does not match TensorRT input {input_shape}")
                        buffers[input_name][:actual_batch].copy_(images)
                        if actual_batch < batch:
                            buffers[input_name][actual_batch:].copy_(
                                buffers[input_name][actual_batch - 1:actual_batch].expand(
                                    batch - actual_batch, -1, -1, -1,
                                )
                            )
                        if not context.execute_async_v3(stream.cuda_stream):
                            raise RuntimeError("TensorRT inference failed")
                        stream.synchronize()
                        labels = buffers["labels"][:actual_batch].cpu().long()
                        boxes = buffers["boxes"][:actual_batch].cpu()
                        scores = buffers["scores"][:actual_batch].cpu()
                        results = {}
                        for i, target in enumerate(targets):
                            # CocoDetection stores orig_size as [width, height].
                            orig_w, orig_h = target["orig_size"].tolist()
                            scale = boxes.new_tensor([orig_w / width, orig_h / height] * 2)
                            results[int(target["image_id"].item())] = {
                                "labels": labels[i], "boxes": boxes[i] * scale, "scores": scores[i],
                            }
                        evaluator.update(results)
                        if report_dir is not None:
                            predictions.update(results)
            finally:
                # Do not release/reuse buffers while queued CUDA work is running.
                stream.synchronize()

            evaluator.synchronize_between_processes()
            evaluator.accumulate()
            evaluator.summarize()
            if report_dir is not None:
                save_validation_reports(
                    evaluator, predictions, report_dir,
                    cfg.val_conf_threshold, cfg.val_match_iou_threshold,
                )
    except Exception:
        logger.exception("An error occurred during TensorRT evaluation.")
        raise


if __name__ == "__main__":
    if os.name != "nt":
        os.setsid()
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", required=True)
    parser.add_argument("--dataset", required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    cfg = build_config.build_eval_config(args.params, args.dataset)
    eval(logging.getLogger("rtdetr.eval"), cfg, Path(cfg.output_dir))
