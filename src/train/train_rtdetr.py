import json
from logging import Logger
import random

import numpy as np
import torch

from externals.rtdetrv4.engine.misc import dist_utils
from externals.rtdetrv4.engine.solver import DetSolver
from externals.rtdetrv4.engine.solver.det_engine import evaluate
from src.core import build_config
from src.core.validator import save_validation_reports


def train(logger: Logger, cfg=None):
    """Train, then evaluate the existing best checkpoint once and write its reports."""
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
        save_best_reports(logger, solver)

    except Exception as e:
        # Logger 출력
        logger.exception(f"An error occured during training: {str(e)}")
        raise


def save_best_reports(logger: Logger, solver: DetSolver) -> None:
    """Evaluate the existing stage-best checkpoint once; reuse its COCO matches and CPU predictions for reports.

    Normal epoch evaluation and the standalone eval entry point remain unchanged.
    All ranks evaluate their validation shard; only the main rank writes reports.
    """
    if dist_utils.is_dist_available_and_initialized():
        torch.distributed.barrier()
    # The solver saves stage 2 only when it improves the global best AP.
    checkpoint = next((solver.output_dir / name
                       for name in ("best_stg2.pth", "best_stg1.pth")
                       if (solver.output_dir / name).is_file()), None)
    if checkpoint is None:
        raise FileNotFoundError(f"No stage-best checkpoint found in {solver.output_dir}")
    logger.info("Evaluating best checkpoint for reports: %s", checkpoint)
    solver.load_eval_weights(str(checkpoint))
    model = solver.ema.module if solver.ema else solver.model
    predictions = {}
    stats, evaluator = evaluate(
        model, solver.criterion, solver.postprocessor, solver.val_dataloader,
        solver.evaluator, solver.device,
        conf_threshold=solver.cfg.val_conf_threshold,
        iou_threshold=solver.cfg.val_match_iou_threshold,
        console_file=solver.cfg.console_file,
        report_predictions=predictions,
    )
    # COCO matches are already synchronized by evaluate(). Gather only raw predictions.
    gathered = dist_utils.all_gather(predictions)
    if not dist_utils.is_main_process():
        return
    predictions = {image_id: result for shard in gathered for image_id, result in shard.items()}
    output = solver.output_dir / "validation"
    save_validation_reports(
        evaluator, predictions, output,
        conf_threshold=solver.cfg.val_conf_threshold,
        match_iou_threshold=solver.cfg.val_match_iou_threshold,
    )
    with (output / "metrics.json").open("w", encoding="utf-8") as file:
        json.dump({"checkpoint": str(checkpoint), "split": "val", "metrics": stats},
                  file, ensure_ascii=False, allow_nan=False, indent=2)
    logger.info("Best checkpoint reports saved: %s", output)
