"""Prepare chart coordinates from validator reports without Qt or reevaluation."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal, TypedDict


class ReportCurve(TypedDict):
    x: list[float]
    y: list[list[float | None]]


@dataclass
class CurveData:
    """Owned display coordinates in [0, 1], with explicit axis labels."""

    x: list[float]
    y: list[float]
    xlabel: str
    ylabel: str


def _select_curve(
    curves: dict[str, ReportCurve], category: int,
    key: Literal["PR", "P", "R", "F1"], xlabel: str, ylabel: str,
) -> CurveData:
    curve = curves.get(key)
    result = CurveData([], [], xlabel, ylabel)
    if not curve or not 0 <= category < len(curve["y"]):
        return result
    values = curve["y"][category]
    if len(curve["x"]) != len(values):
        raise ValueError(f"{key} curve x/y lengths differ")
    for x, y in zip(curve["x"], values):
        if y is not None and isfinite(x) and isfinite(y):
            result.x.append(x)
            result.y.append(y)
    return result


def build_pr_curve(curves: dict[str, ReportCurve], category: int) -> CurveData:
    """Copy recall/precision pairs; category is zero-based, aggregate is last."""
    return _select_curve(curves, category, "PR", "Recall", "Precision")


def build_precision_curve(curves: dict[str, ReportCurve], category: int) -> CurveData:
    """Copy confidence/precision pairs, omitting undefined pairs without mutation."""
    return _select_curve(curves, category, "P", "Confidence", "Precision")


def build_recall_curve(curves: dict[str, ReportCurve], category: int) -> CurveData:
    """Copy confidence/recall pairs, omitting undefined pairs without mutation."""
    return _select_curve(curves, category, "R", "Confidence", "Recall")


def build_f1_curve(curves: dict[str, ReportCurve], category: int) -> CurveData:
    """Copy confidence/F1 pairs computed by validator; do not recompute metrics."""
    return _select_curve(curves, category, "F1", "Confidence", "F1")
