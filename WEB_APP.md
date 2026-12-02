# Trainer web app

Run the web UI with the same Python environment used for training:

```bash
cd /workspace/codes
python run_web.py
```

Open the access URL printed by the command. The URL contains a random access token;
it is kept in the browser tab's session storage and removed from the address bar.
The server imports neither Qt nor Torch. Train and Eval workers use this same
Python interpreter, so the training dependencies must be installed there.

## SSH access

The current Docker setup binds to `0.0.0.0:8080` inside the container. Its bridge
IP is `172.17.0.2`; `allowed_clients` includes the Docker host `172.17.0.1` for
SSH forwarding and the client PC `192.168.0.35`. From the local computer:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18080:172.17.0.2:8080 mingyu_jang@192.168.0.188
```

Open `http://127.0.0.1:18080/#token=...` using the token printed by the server.
SSH carries web traffic through port 22; the HTTP service listens on port 8080.
Recheck the container IP if it is recreated. `allowed_clients` restricts source
IP addresses, and `port` specifies the server's listening port.

When the web process is inside Docker, either use Linux host networking with the
loopback defaults, or publish the container port to the remote host's loopback
address (`-p 127.0.0.1:8080:8080`). For the latter, set `host: 0.0.0.0` in the
container and put the actual Docker bridge peer IP in `allowed_clients`. The
allowlist checks the direct peer address, not forwarded headers. Keep the local
SSH tunnel bound to `127.0.0.1`.

For direct private-network access, set `host` to a local interface on the server
and `allowed_clients` to the client's exact IP. Open the server's address and
port with the printed token. The built-in server is a single-user HTTP service;
use the SSH tunnel when encryption is required. It does not change firewall rules.

## Relocatable paths

All paths entered in the browser use forward slashes and are relative to
`path_root` from `config/web.yml`. Its default `.` means the project directory,
regardless of the shell's working directory. Absolute paths and paths escaping
that root are rejected. Selecting files browses the execution computer; it does
not upload local PC files or send `U:` paths to Linux.

For a deployment such as:

```text
/workspace/                 # also mounted as U: on the local PC
  datasets/sample/
  weights/model.pth
  codes/your_project/
```

set `path_root: ../..` in `codes/your_project/config/web.yml`. Browser inputs are
then `datasets/sample`, `weights/model.pth`, and `output`. Project code and presets
continue to use `config.ROOT_PATH`; only user data/output paths use `path_root`.
`state_dir` is relative to `path_root`. Change `config/config.py` constants
`OUTPUT_ROOT`, `RUNS_FOLDER`, and `LOGS_FOLDER` to change shared output defaults.

Applying or typing an output root creates:

```text
output/
  runs/train/<run>/          # YAML, checkpoints, reports, process console
  runs/eval/<run>/
  runs/predict/              # reserved; no web Predict UI
  logs/train/<run>/          # existing training log/metric destinations
  logs/eval/<run>/
  logs/predict/
```

Use Enter, leave the output field, or press Apply to create a typed path. Existing
files are preserved; reusing a run name is rejected. Dataset folders use the same
layout and checks as Qt: `data.yaml` or `data.yml`, `images/<split>`,
`labels/<split>`, and `annotations/instances_<split>.json`. Train needs train/val;
Eval can use a val-only or test-only dataset. Selecting a training checkpoint defaults
to Fine-tune: compatible model weights are loaded, while epoch and optimizer state
start fresh. Incompatible class heads and resolution-dependent buffers retain their
new initialization. Choose Resume explicitly to restore a checkpoint from the same
training configuration, including epoch and optimizer state. Both modes require a
selected checkpoint; selecting a file preserves an explicitly selected Resume mode.

## Execution and dashboards

The web app calls the shared `prepare_training`, `save_run_config`,
`TrainingProcess`, `read_metrics`, and `calculate_metrics` services. Model loading,
training, evaluation and report generation happen only in the child process.
Eval uses the existing evaluation function and one solver validation pass. Train
keeps its existing final best-checkpoint report generation.

The dashboard reads completed metric rows and console files every 30 seconds
(configurable with `refresh_seconds`). Refresh also reads them immediately.
The enlarged HUD shows dataset readiness, both weight selections and execution
state. The dashboard provides loss/AP charts, final PR/P/R/F1 curves, class
metrics, a confusion matrix, logs and downloadable report/configuration files.
Predict and advanced augmentation editing are intentionally absent.

`run_web.py` owns a separate web server process, which owns the Train/Eval worker
and its DataLoader children. Workers use the same Python environment and write
their output to files. They no longer start through `nohup` or Windows detached mode.

Closing the browser or SSH tunnel leaves jobs running. Stopping `run_web.py`
with Ctrl+C, SIGTERM or SIGHUP closes its control pipe. The server stops accepting
requests, terminates its worker tree, waits for exit, saves `stopped`, and releases
the HTTP port. If the launcher is forcibly killed, pipe closure still requests
server cleanup. Linux uses the worker process group; Windows uses `taskkill /T /F`.
Stop the launcher, rather than forcibly killing the web server child itself.
Shutdown stops work immediately; it does not save a new training checkpoint.

Run history survives browser/server restarts. A legacy worker from an earlier server
session is shown as **detached**: its files remain readable, new jobs are blocked,
and its final status is recovered from `process_status.json`. Stop is available
only for workers started by the current server; use the remote terminal to manage
an older worker. If an external kill or machine shutdown prevents that worker
from writing its final status, verify the worker is gone before removing that
run's metadata entry from `state_dir` to release the stale active-job guard.

## Files

- `run_web.py`: launcher and web server process owner.
- `config/web.yml`: networking, path root, history location, refresh interval.
- `app/web_server.py`: authenticated API, server file browser and process ownership.
- `app/web/index.html`, `app/web/app.js`, `app/web/style.css`: UI assets.
- `src/core/training_config.py`: shared dataset checks, output layout and YAML saving.
- `src/train/training_process.py`: shared process owner and Train/Eval worker entry point.

No additional web framework or frontend build step is required.
