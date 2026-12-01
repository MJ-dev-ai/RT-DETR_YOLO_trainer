from pathlib import Path

ROOT_PATH = Path(__file__).resolve().parent.parent
RTDETR_PATH = ROOT_PATH / "externals" / "rtdetrv4"
DEFAULT_CONFIG_PATH = RTDETR_PATH / "configs" / "defaults.yml"
DATASET_YAML_PATH = ROOT_PATH / "config" / "dataset.yml"
PARAMS_YAML_PATH = ROOT_PATH / "config" / "params.yml"