"""Own the web server process and stop its jobs when this launcher exits."""
import os
import signal
import subprocess
import sys

from config import config


def main() -> int:
    """Keep the server alive through stdin; closing the pipe requests cleanup."""
    def interrupt(signum, frame):
        raise KeyboardInterrupt

    signals = [signal.SIGINT, signal.SIGTERM]
    signals += [getattr(signal, name) for name in ("SIGHUP", "SIGBREAK")
                if hasattr(signal, name)]
    handlers = {number: signal.signal(number, interrupt) for number in signals}
    process = None
    try:
        process = subprocess.Popen(
            [sys.executable, "-u", "-m", "app.web_server", "--parent-pipe",
             *sys.argv[1:]],
            cwd=config.CODE_PATH, stdin=subprocess.PIPE,
            start_new_session=os.name != "nt",
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
        )
        return process.wait()
    except KeyboardInterrupt:
        return 0
    finally:
        # Do not interrupt the server while it is stopping its worker tree.
        for number in handlers:
            signal.signal(number, signal.SIG_IGN)
        try:
            if process is not None:
                process.stdin.close()
                process.wait()
        finally:
            for number, handler in handlers.items():
                signal.signal(number, handler)


if __name__ == "__main__":
    raise SystemExit(main())
