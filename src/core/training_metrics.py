"""Read completed epoch records and calculate UI-independent dashboard values."""
from dataclasses import dataclass
import json
import math
from pathlib import Path


def number(value: object) -> float | None:
    return (float(value) if isinstance(value, (int, float))
            and not isinstance(value, bool) and math.isfinite(value) else None)


def metric_values(record: dict) -> dict:
    """Extract comparable epoch metrics; missing values remain absent, not zero."""
    values = {key: number(value) for key, value in record.items()}
    ap = record.get("test_coco_eval_bbox", [])
    values["map"] = number(ap[0]) if isinstance(ap, list) and ap else None
    values["map50"] = number(ap[1]) if isinstance(ap, list) and len(ap) > 1 else None
    p, r = values.get("test_precision"), values.get("test_recall")
    values["f1"] = (2 * p * r / (p + r) if p + r else 0.0) if p is not None and r is not None else None
    return values


@dataclass(frozen=True)
class TrainingMetrics:
    """Numeric epoch rows and progress shared by desktop and web views."""
    rows: list[dict]
    epoch: int
    total_epochs: int

    @property
    def latest(self) -> dict:
        return self.rows[-1] if self.rows else {}


def read_metrics(path: Path | None) -> list[dict]:
    """Read complete JSONL epochs, ignoring partial lines and keeping the latest duplicate."""
    if path is None or not path.is_file():
        return []
    by_epoch = {}
    with path.open(encoding="utf-8") as file:
        for line in file:
            if not line.endswith("\n"):
                continue
            try:
                stats = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (isinstance(stats, dict) and type(stats.get("epoch")) is int
                    and stats["epoch"] >= 0):
                by_epoch[stats["epoch"]] = stats
    return [by_epoch[epoch] for epoch in sorted(by_epoch)]


def calculate_metrics(records: list[dict], total_epochs: int) -> TrainingMetrics:
    """Calculate AP/F1 and one-based progress without changing the input records."""
    rows = [metric_values(record) for record in records]
    epoch = int(rows[-1]["epoch"]) + 1 if rows else 0
    return TrainingMetrics(rows, epoch, total_epochs)
