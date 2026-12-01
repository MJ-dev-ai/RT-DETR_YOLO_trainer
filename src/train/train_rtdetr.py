from externals.rtdetrv4.engine.solver import DetSolver
from src.core import build_config
from logging import Logger
import random
import numpy as np
import torch

def train(logger: Logger, cfg=None):
    """Train with an app-owned config, or build one for standalone execution."""
    try:
        if cfg is None:
            cfg = build_config.build_train_config()

        random.seed(cfg.seed)
        np.random.seed(cfg.seed)
        torch.manual_seed(cfg.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(cfg.seed)
        solver = DetSolver(cfg)
        solver.fit()

    except Exception as e:
        # Logger 출력
        logger.exception(f"An error occured during training: {str(e)}")
        raise