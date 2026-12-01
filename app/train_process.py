"""Training entry point launched by the desktop app in a separate process."""
import argparse
import logging

from src.core.build_config import build_train_config
from src.train.train_rtdetr import train


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--params", required=True)
    parser.add_argument("--dataset", required=True)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(message)s")
    logger = logging.getLogger("rtdetr.train")
    cfg = build_train_config(args.params, args.dataset)
    logger.info("Run: %s", cfg.output_dir)
    logger.info("Console: %s", cfg.console_file)
    train(logger, cfg)


if __name__ == "__main__":
    main()
