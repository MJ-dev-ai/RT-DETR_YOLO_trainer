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
