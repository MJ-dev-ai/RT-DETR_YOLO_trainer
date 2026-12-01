from pathlib import Path

CODE_PATH = Path(__file__).resolve().parent.parent
# Deployed layout: <workspace>/codes/run.py. Keep the flat development checkout usable.
ROOT_PATH = CODE_PATH.parent if CODE_PATH.name == "codes" else CODE_PATH
RTDETR_PATH = CODE_PATH / "externals" / "rtdetrv4"
WEIGHTS_PATH = ROOT_PATH / "weights"
TEACHER_WEIGHTS_PATH = (WEIGHTS_PATH if CODE_PATH.name == "codes"
                        else RTDETR_PATH / "weights")
DEFAULT_CONFIG_PATH = RTDETR_PATH / "configs" / "defaults.yml"
DATASET_YAML_PATH = CODE_PATH / "config" / "dataset.yml"
PARAMS_YAML_PATH = CODE_PATH / "config" / "params.yml"
OUTPUT_ROOT = Path(".") if CODE_PATH.name == "codes" else Path("output")
RUNS_FOLDER = "runs"
LOGS_FOLDER = "logs"
