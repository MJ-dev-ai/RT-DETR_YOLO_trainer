"""Training metric cards, curves and history backed by completed epoch records."""
import math
from datetime import timedelta

from PySide6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis
from PySide6.QtCore import QMargins, QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QBoxLayout, QFrame, QHBoxLayout, QHeaderView, QLabel,
    QTableWidgetItem, QVBoxLayout,
)


def number(value):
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


class TrainingDashboard:
    """Own chart series and metric cards within the existing main-window UI."""

    def __init__(self, window):
        self.window = window
        self.cards = {}
        row = QHBoxLayout()
        for key, title in (("test_precision", "PRECISION"), ("test_recall", "RECALL"),
                           ("f1", "F1"), ("map50", "mAP 50")):
            card = QFrame()
            card.setStyleSheet("QFrame {background:#19231c; border:1px solid #344b3b; border-radius:7px;} QLabel {border:none;}")
            layout = QVBoxLayout(card)
            label = QLabel(title)
            label.setStyleSheet("color:#8ba292; font-size:11px;")
            value = QLabel("—")
            value.setStyleSheet("color:#e1f4e7; font-size:23px; font-weight:600;")
            layout.addWidget(label)
            layout.addWidget(value)
            row.addWidget(card)
            self.cards[key] = value
        window.ui.trainDashboardLayout.insertLayout(2, row)
        window.trainChartsTab.layout().setDirection(QBoxLayout.Direction.LeftToRight)
        window.trainConsoleGroup.setMaximumHeight(145)
        window.ui.trainDashboardLayout.setStretchFactor(window.trainDashboardTabs, 1)
        window.trainLossCardTitle.setText("TRAIN TOTAL LOSS")
        window.trainLossCardValue.setToolTip("보조·증류 loss를 포함한 전체 학습 loss")
        self.loss = self._chart(window.trainLossChart, "Loss · train / val", [
            (f"{prefix}_loss_{name}", f"{label} {name}", color, prefix == "test_val")
            for name, color in (("mal", "#62dfa0"), ("bbox", "#67baff"), ("giou", "#f2c66d"))
            for prefix, label in (("train", "Train"), ("test_val", "Val"))
        ], False)
        self.metrics = self._chart(window.trainMetricsChart, "Validation metrics", [
            ("map", "mAP 50–95", "#62dfa0", False),
            ("map50", "mAP 50", "#b0df76", False),
            ("test_precision", "Precision", "#67baff", False),
            ("test_recall", "Recall", "#f2c66d", False),
            ("f1", "F1", "#d89cf1", False),
        ], True)
        self.columns = [
            ("epoch", "Epoch"), ("train_loss_mal", "MAL"),
            ("train_loss_bbox", "BBox"), ("train_loss_giou", "GIoU"),
            ("test_val_loss", "Val loss"), ("map", "mAP 50–95"),
            ("map50", "mAP 50"), ("test_precision", "Precision"),
            ("test_recall", "Recall"), ("f1", "F1"),
            ("train_lr", "LR"), ("test_tp", "TP"), ("test_fp", "FP"), ("test_fn", "FN"),
        ]
        table = window.trainHistoryTable
        table.setColumnCount(len(self.columns))
        table.setHorizontalHeaderLabels([title for _, title in self.columns])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.reset()

    def _chart(self, frame, title, definitions, bounded):
        layout = frame.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()
        chart = QChart()
        chart.setTitle(title)
        chart.setMargins(QMargins(4, 4, 4, 4))
        chart.setBackgroundBrush(QColor("#0d1410"))
        chart.setTitleBrush(QColor("#c8dfcf"))
        chart.legend().setLabelColor(QColor("#c8dfcf"))
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
        x, y = QValueAxis(), QValueAxis()
        x.setTitleText("Epoch")
        x.setLabelFormat("%d")
        y.setLabelFormat("%.2f")
        for axis in (x, y):
            axis.setLabelsColor(QColor("#9db8a7"))
            axis.setTitleBrush(QColor("#9db8a7"))
            axis.setGridLineColor(QColor("#26392d"))
            axis.setLinePenColor(QColor("#486350"))
        chart.addAxis(x, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(y, Qt.AlignmentFlag.AlignLeft)
        series = {}
        for key, label, color, dashed in definitions:
            line = QLineSeries()
            line.setName(label)
            pen = QPen(QColor(color), 2)
            if dashed:
                pen.setStyle(Qt.PenStyle.DashLine)
            line.setPen(pen)
            line.setPointsVisible(True)
            chart.addSeries(line)
            line.attachAxis(x)
            line.attachAxis(y)
            series[key] = line
        view = QChartView(chart)
        view.setRenderHint(QPainter.RenderHint.Antialiasing)
        view.setMinimumHeight(230)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(view)
        return chart, x, y, series, bounded

    def reset(self):
        self.render([], 0)

    def render(self, records: list[dict], total_epochs: int) -> None:
        """Render completed epochs; one completed epoch is visible as a point."""
        w = self.window
        rows = [metric_values(record) for record in records]
        latest = rows[-1] if rows else {}
        for key, label in self.cards.items():
            value = latest.get(key)
            label.setText(f"{value:.4f}" if value is not None else "—")
        for chart, x, y, series, bounded in (self.loss, self.metrics):
            high = 0.0
            for key, line in series.items():
                points = [QPointF(row["epoch"] + 1, row[key]) for row in rows
                          if row.get(key) is not None]
                line.replace(points)
                high = max(high, max((point.y() for point in points), default=0))
            last = int(latest.get("epoch", 0)) + 1
            x.setRange(0.5, max(2, last + 0.5))
            x.setTickType(QValueAxis.TickType.TicksDynamic)
            x.setTickAnchor(1)
            x.setTickInterval(max(1, math.ceil(last / 5)))
            y.setRange(0, 1 if bounded else max(1, high * 1.15))
            chart.setTitle(chart.title().split(" · awaiting")[0] +
                           (" · awaiting first epoch" if not rows else ""))
        table = w.trainHistoryTable
        table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, (key, _) in enumerate(self.columns):
                value = row.get(key)
                if value is None:
                    text = "—"
                elif key == "epoch":
                    text = str(int(value) + 1)
                elif key in ("test_tp", "test_fp", "test_fn"):
                    text = str(int(value))
                else:
                    text = f"{value:.6g}" if key == "train_lr" else f"{value:.4f}"
                table.setItem(i, j, QTableWidgetItem(text))
        if not rows:
            return
        epoch = int(latest["epoch"]) + 1
        w.trainEpochCardValue.setText(f"{epoch} / {total_epochs}")
        w.trainProgressBar.setValue(epoch)
        for key, label in (("train_loss", w.trainLossCardValue), ("map", w.trainMapCardValue)):
            value = latest.get(key)
            label.setText(f"{value:.4f}" if value is not None else "—")
        eta = latest.get("eta_seconds")
        w.trainEtaCardValue.setText(str(timedelta(seconds=int(eta))) if eta is not None else "—")
        conf, iou = latest.get("test_conf_threshold"), latest.get("test_match_iou_threshold")
        hint = f"Validation · confidence={conf}, match IoU={iou}"
        for key in ("test_precision", "test_recall", "f1"):
            self.cards[key].setToolTip(hint)
