from externals.rtdetrv4 import engine
from src.core.build_config import build_eval_config
from pathlib import Path
from config import config
import torch
from torch import nn

class ExportModel(nn.Module):
    def __init__(self, model, postprocessor, input_size=(544, 544)):
        super().__init__()
        self.model = model
        self.postprocessor = postprocessor
        self.height, self.width = input_size

    def forward(self, x):
        outputs = self.model(x)
        sizes = torch.tensor([[self.width, self.height]], dtype=x.dtype, device=x.device)
        return self.postprocessor(outputs, sizes)

def export_onnx(
        params_yml: Path | str,
        dataset_yml: Path | str,
        output_path: Path | str) -> None:
    """Export the model to ONNX format.

    Validate file paths and preserve the cause of ONNX export failures.

    Args:
        params_yml (Path | str): Path to the model parameters yaml file.
        dataset_yml (Path | str): Path to the dataset directory for eval config.
        output_path (Path | str): Path to save the exported ONNX model. Folder path or ONNX file path required.

    Example:
        export_onnx(
            params_yml=Path("configs/rtdetr_r50_1x.yaml"),
            dataset_yml=Path("datasets/coco"),
            output_path=Path("exported_model.onnx")
        )
    """
    # Convert Relative Path to Absolute Path
    params_yml = (config.ROOT_PATH / params_yml).resolve()
    dataset_yml = (config.ROOT_PATH / dataset_yml).resolve()
    output_path = (config.ROOT_PATH / output_path).resolve()

    for label, path in (("parameters YAML", params_yml), ("dataset YAML", dataset_yml)):
        if not path.exists():
            raise FileNotFoundError(f"[ONNX inputs] Missing {label}: {path}")
        if not path.is_file():
            raise ValueError(f"[ONNX inputs] Expected a {label} file: {path}")

    cfg = build_eval_config(params_yml, dataset_yml)
    weights_path = Path(cfg.loaded_weights_path)
    input_size = cfg.yaml_cfg["eval_spatial_size"]

    if output_path.suffix.lower() != ".onnx":
        output_path = output_path / f"{weights_path.stem}.onnx"
    if output_path.is_dir():
        raise IsADirectoryError(f"[ONNX output] Expected a file: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_model = cfg.model.deploy()
    postprocessor = cfg.postprocessor.deploy()
    export_model = ExportModel(output_model, postprocessor, input_size=input_size)
    export_model.cpu().eval()
    dummy_input = torch.randn(1, 3, input_size[0], input_size[1])

    try:
        torch.onnx.export(
            model=export_model,
            args=(dummy_input,),
            f=str(output_path),
            opset_version=17,
            input_names=["images"],
            output_names=["labels", "boxes", "scores"],
            dynamo=False,
        )
    except Exception as e:
        raise RuntimeError(f"Failed to export ONNX to {output_path}: {e}") from e

def export_tensorrt(onnx_path: str | Path, engine_path: str | Path) -> None:
    """Build a TensorRT 11 engine from ONNX using the model's declared types.
    Args:
        onnx_path (str | Path): Path to the ONNX model file.
        engine_path (str | Path): Path to save the exported TensorRT engine file.

    Example:
        export_tensorrt(
            onnx_path=Path("exported_model.onnx"),
            engine_path=Path("exported_model.trt")
        )
    """
    import tensorrt as trt
    
    onnx_path = (config.ROOT_PATH / onnx_path).resolve()
    engine_path = (config.ROOT_PATH / engine_path).resolve()

    if not onnx_path.is_file():
        raise FileNotFoundError(f"ONNX model file not found: {onnx_path}")

    logger = trt.Logger(trt.Logger.WARNING)
    builder = trt.Builder(logger)
    # TensorRT 11 uses explicit batch and strong typing by default.
    network = builder.create_network()
    parser = trt.OnnxParser(network, logger)

    with open(onnx_path, "rb") as f:
        if not parser.parse(f.read()):
            error_msgs = "\n".join(str(parser.get_error(i)) for i in range(parser.num_errors))
            raise RuntimeError(f"Failed to parse ONNX model:\n{error_msgs}")

    build_config = builder.create_builder_config()
    build_config.set_memory_pool_limit(
        trt.MemoryPoolType.WORKSPACE, 1 << 30
    )

    serialized_engine = builder.build_serialized_network(network, build_config)
    if serialized_engine is None:
        raise RuntimeError("Failed to build TensorRT engine.")

    engine_path.parent.mkdir(parents=True, exist_ok=True)
    engine_path.write_bytes(bytes(serialized_engine))
