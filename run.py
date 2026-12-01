import logging
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow


def main() -> int:
    """Create the app logger and run the fullscreen main window."""
    log_path = Path(__file__).resolve().parent / "output/logs/app.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("rtdetr.app")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )
    handlers = [logging.FileHandler(log_path, encoding="utf-8"),
                logging.StreamHandler()]
    for handler in handlers:
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    try:
        application = QApplication(sys.argv)
        application.setApplicationName("RT-DETR Studio")
        window = MainWindow(logger)
        window.showFullScreen()
        logger.info("Application started")
        return application.exec()
    except Exception:
        logger.exception("Application failed")
        raise
    finally:
        logger.info("Application stopped")
        for handler in handlers:
            logger.removeHandler(handler)
            handler.close()


if __name__ == "__main__":
    sys.exit(main())
