"""Training metric cards, curves and history backed by completed epoch records."""
import math
from datetime import timedelta
from typing import TYPE_CHECKING

from PySide6.QtCharts import QChart, QLineSeries, QValueAxis
from PySide6.QtCore import QEvent, QMargins, QObject, QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout, QFrame, QGraphicsScene, QHeaderView, QLabel, QSizePolicy,
    QTableWidgetItem, QVBoxLayout,
)


from src.core.training_metrics import TrainingMetrics
from src.dashboard.curves import CurveData, build_training_curve

if TYPE_CHECKING:
    from app.main_window import MainWindow


class TrainingDashboard(QObject):
    """Own rendered training charts and metric cards within the main-window UI."""

    def __init__(self, window: "MainWindow") -> None:
        super().__init__(window)
        self.window = window
        self.cards = {}
        row = window.ui.trainMetricsLayout
        row.setSpacing(6)
        for key, title in (("test_precision", "PRECISION"), ("test_recall", "RECALL"),
                           ("f1", "F1"), ("map50", "mAP 50")):
            card = QFrame()
            card.setStyleSheet("QFrame {background:#1b1d22; border:1px solid #343740; border-radius:7px;} QLabel {border:none;}")
            layout = QVBoxLayout(card)
            layout.setContentsMargins(8, 6, 8, 6)
            layout.setSpacing(4)
            label = QLabel(title)
            label.setStyleSheet("color:#9a9fac; font-size:12px;")
            value = QLabel("—")
            value.setStyleSheet("color:#eceef3; font-size:23px; font-weight:600;")
            layout.addWidget(label)
            layout.addWidget(value)
            row.addWidget(card)
            self.cards[key] = value
        window.trainChartsTab.layout().setDirection(QBoxLayout.Direction.LeftToRight)
        window.ui.trainDashboardLayout.setStretchFactor(window.trainDashboardTabs, 1)
        window.trainLossCardTitle.setText("TRAIN LOSS")
        window.ui.trainMapCardTitle.setText("mAP 50–95")
        window.ui.trainEtaCardTitle.setText("ETA")
        window.trainLossCardValue.setToolTip("보조·증류 loss를 포함한 전체 학습 loss")
        self.loss_chart = QPixmap()
        self.metrics_chart = QPixmap()
        self.loss_view = QLabel()
        self.metrics_view = QLabel()
        for frame, label in (
            (window.trainLossChart, self.loss_view),
            (window.trainMetricsChart, self.metrics_view),
        ):
            layout = frame.layout()
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().hide()
                    item.widget().deleteLater()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setMinimumSize(1, 230)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(label)
            label.installEventFilter(self)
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
        self.render(TrainingMetrics([], 0, 0))

    def create_chart(
        self, title: str,
        curves: list[tuple[CurveData, str, str, bool]],
        last_epoch: int, bounded: bool,
    ) -> QPixmap:
        """Render prepared epoch curves; scores use [0, 1], losses auto-scale."""
        chart = QChart()
        chart.setTitle(title)
        chart.setMargins(QMargins(4, 4, 4, 4))
        chart.setBackgroundBrush(QColor("#131519"))
        chart.setTitleBrush(QColor("#c6cad4"))
        chart.legend().setLabelColor(QColor("#c6cad4"))
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
        x, y = QValueAxis(), QValueAxis()
        x.setTitleText("Epoch")
        x.setLabelFormat("%d")
        y.setLabelFormat("%.2f")
        for axis in (x, y):
            axis.setLabelsColor(QColor("#a1a7b4"))
            axis.setTitleBrush(QColor("#a1a7b4"))
            axis.setGridLineColor(QColor("#2c3039"))
            axis.setLinePenColor(QColor("#505663"))
        chart.addAxis(x, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(y, Qt.AlignmentFlag.AlignLeft)
        high = 0.0
        for curve, label, color, dashed in curves:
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
            line.replace([QPointF(a, b) for a, b in zip(curve.x, curve.y)])
            high = max(high, max(curve.y, default=0))
        x.setRange(0.5, max(2, last_epoch + 0.5))
        x.setTickType(QValueAxis.TickType.TicksDynamic)
        x.setTickAnchor(1)
        x.setTickInterval(max(1, math.ceil(last_epoch / 5)))
        y.setRange(0, 1 if bounded else max(1, high * 1.15))
        scene = QGraphicsScene()
        scene.addItem(chart)
        chart.resize(900, 600)
        scene.setSceneRect(0, 0, 900, 600)
        pixmap = QPixmap(900, 600)
        pixmap.fill(QColor("#131519"))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        try:
            scene.render(painter)
        finally:
            painter.end()
        return pixmap

    def display_charts(self) -> None:
        """Fit cached images to labels without rebuilding curves on resize."""
        for label, image in (
            (self.loss_view, self.loss_chart), (self.metrics_view, self.metrics_chart),
        ):
            if not image.isNull():
                label.setPixmap(image.scaled(
                    label.size(), Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                ))

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Resize:
            self.display_charts()
        return super().eventFilter(watched, event)

    def render(self, metrics: TrainingMetrics) -> None:
        """Render completed epochs; one completed epoch is visible as a point."""
        w = self.window
        rows = metrics.rows
        latest = metrics.latest
        for key, label in self.cards.items():
            value = latest.get(key)
            label.setText(f"{value:.4f}" if value is not None else "—")
        loss_curves = [
            (build_training_curve(rows, f"{prefix}_loss_{name}", "Loss"),
             f"{label} {name}", color, prefix == "test_val")
            for name, color in (("mal", "#62dfa0"), ("bbox", "#67baff"), ("giou", "#f2c66d"))
            for prefix, label in (("train", "Train"), ("test_val", "Val"))
        ]
        metric_curves = [
            (build_training_curve(rows, key, "Score"), label, color, False)
            for key, label, color in (
                ("map", "mAP 50–95", "#62dfa0"), ("map50", "mAP 50", "#b0df76"),
                ("test_precision", "Precision", "#67baff"),
                ("test_recall", "Recall", "#f2c66d"), ("f1", "F1", "#d89cf1"),
            )
        ]
        last_epoch = int(latest.get("epoch", 0)) + 1
        suffix = " · awaiting first epoch" if not rows else ""
        self.loss_chart = self.create_chart(
            "Loss · train / val" + suffix, loss_curves, last_epoch, False,
        )
        self.metrics_chart = self.create_chart(
            "Validation metrics" + suffix, metric_curves, last_epoch, True,
        )
        self.display_charts()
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
        epoch = metrics.epoch
        w.trainEpochCardValue.setText(f"{epoch} / {metrics.total_epochs}")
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
