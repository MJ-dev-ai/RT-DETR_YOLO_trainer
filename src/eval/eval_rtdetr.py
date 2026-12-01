import random
from logging import Logger

import numpy as np
import torch

from externals.rtdetrv4.engine.solver import DetSolver
from src.core import build_config

def eval(logger: Logger, cfg=None) -> None:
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
        solver.val()

    except Exception:
        logger.exception("An error occurred during evaluation.")
        raise
