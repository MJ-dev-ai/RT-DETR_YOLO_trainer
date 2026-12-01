"""Own training process execution without Qt or model imports."""
import argparse
import logging
import os
from pathlib import Path
import signal
import subprocess
import sys

from config import config
from src.core.training_config import TrainingRun


class TrainingProcess:
    """Own one training child and its output file, independent of any event loop.

    Call poll() and read_output() from the UI timer. stop() signals the entire
    process group; the caller keeps polling until exit before starting again.
    """

    def __init__(self) -> None:
        self.process: subprocess.Popen | None = None
        self.output_path: Path | None = None
        self.output_offset = 0
        self.stop_requested = False
        self.stop_process: subprocess.Popen | None = None

    @property
    def running(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def start(self, run: TrainingRun) -> None:
        """Launch the same Python/module command as the Qt application."""
        if self.running or self.stop_process is not None:
            raise ValueError("Training is already running")
        self.output_path = run.params_path.parent / "process_console.log"
        self.output_offset = 0
        self.stop_requested = False
        self.process = None
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1",
                   RTDETR_PROGRESS="1")
        with self.output_path.open("wb") as output:
            self.process = subprocess.Popen(
                [sys.executable, "-u", "-m", "src.train.training_process", "--params",
                 str(run.params_path), "--dataset", str(run.dataset_path)],
                cwd=config.ROOT_PATH, env=env, stdin=subprocess.DEVNULL,
                stdout=output, stderr=subprocess.STDOUT,
                start_new_session=os.name != "nt",
            )

    def read_output(self) -> bytes:
        """Read new output, bounded to 256 KiB per poll; no pipe can fill up."""
        if self.output_path is None:
            return b""
        with self.output_path.open("rb") as file:
            file.seek(self.output_offset)
            data = file.read(256 * 1024)
            self.output_offset = file.tell()
        return data

    def poll(self) -> int | None:
        """Return the child exit code, or None while it is running/not started."""
        if self.stop_process is not None:
            if self.stop_process.poll() is None:
                return None
            if self.stop_process.returncode and self.running:
                self.process.kill()
            self.stop_process = None
        return self.process.poll() if self.process is not None else None

    def stop(self) -> None:
        """Request termination of training and its DataLoader children."""
        if not self.running or self.stop_requested:
            return
        self.stop_requested = True
        if os.name == "nt":
            try:
                self.stop_process = subprocess.Popen(
                    ["taskkill", "/PID", str(self.process.pid), "/T", "/F"],
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except OSError:
                self.process.kill()
        else:
            try:
                os.killpg(self.process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


if __name__ == "__main__":
    # Keep model imports in the training child, out of the UI and spawn workers.
    from src.core.build_config import build_train_config
    from src.train.train_rtdetr import train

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
