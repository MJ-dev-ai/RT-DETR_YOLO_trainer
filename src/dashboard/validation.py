"""Display validator reports without importing the evaluation runtime."""

from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCharts import QChart, QLineSeries, QValueAxis
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QGraphicsScene, QLabel, QSizePolicy, QTableWidgetItem

from src.dashboard.curves import (
    CurveData, build_f1_curve, build_pr_curve, build_precision_curve,
    build_recall_curve,
)

if TYPE_CHECKING:
    from app.main_window import MainWindow, UiState


class ValidationDashboard:
    """Own evaluation chart handles and image caches; widgets belong to Qt."""

    def __init__(self, window: "MainWindow") -> None:
        self.window = window
        self.pr_chart = QPixmap()
        self.precision_chart = QPixmap()
        self.recall_chart = QPixmap()
        self.f1_chart = QPixmap()
        self.confusion_chart = QPixmap()
        self.curve_view = QLabel("Awaiting evaluation")
        self.matrix_view = QLabel("Awaiting evaluation")
        for frame, label in (
            (window.evalCurveCanvas, self.curve_view),
            (window.evalConfusionCanvas, self.matrix_view),
        ):
            layout = frame.layout()
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().hide()
                    item.widget().deleteLater()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setMinimumSize(1, 1)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(label)
            label.installEventFilter(window)
        self.matrix_image_path: Path | None = None
        self.rendered_eval = None

    def render(self, state: "UiState") -> None:
        """Read report state and update curves, metrics and matrix on the GUI thread."""
        w = self.window
        key = (id(state.eval_report), id(state.eval_metrics), state.eval_class)
        if self.rendered_eval != key:
            self.rendered_eval = key
            rows = state.eval_report.get("classes", [])
            names = ["All classes", *(row["name"] for row in rows)]
            if [w.evalCurveClassCombo.itemText(i) for i in range(w.evalCurveClassCombo.count())] != names:
                w.evalCurveClassCombo.blockSignals(True)
                w.evalCurveClassCombo.clear()
                w.evalCurveClassCombo.addItems(names)
                w.evalCurveClassCombo.setCurrentIndex(state.eval_class)
                w.evalCurveClassCombo.blockSignals(False)
            w.evalPerformanceTable.setRowCount(len(rows))
            columns = ("name", "images", "instances", "precision", "recall", "f1", "ap50", "map")
            for row_index, row in enumerate(rows):
                for column, name in enumerate(columns):
                    value = row.get(name)
                    text = "—" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)
                    w.evalPerformanceTable.setItem(row_index, column, QTableWidgetItem(text))
            values = state.eval_metrics
            ap = values.get("coco_eval_bbox", [])
            p, r = values.get("precision"), values.get("recall")
            f1 = (2*p*r/(p+r) if p+r else 0.0) if p is not None and r is not None else None
            for label, value in ((w.evalMapCardValue, ap[0] if ap else None),
                                  (w.evalPrecisionCardValue, p), (w.evalRecallCardValue, r),
                                  (w.evalF1CardValue, f1)):
                label.setText("—" if value is None else f"{value:.4f}")
            category = state.eval_class - 1 if state.eval_class else len(rows)
            name = names[state.eval_class] if state.eval_class < len(names) else names[0]
            curves = state.eval_report.get("curves", {})
            self.pr_chart = self.create_chart(build_pr_curve(curves, category), name)
            self.precision_chart = self.create_chart(build_precision_curve(curves, category), name)
            self.recall_chart = self.create_chart(build_recall_curve(curves, category), name)
            self.f1_chart = self.create_chart(build_f1_curve(curves, category), name)
        curve_chart = (
            self.pr_chart, self.precision_chart, self.recall_chart, self.f1_chart
        )[state.eval_curve]
        if curve_chart.isNull():
            self.curve_view.setText("Awaiting evaluation")
        else:
            self.curve_view.setPixmap(curve_chart.scaled(
                self.curve_view.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        matrix_path = (state.eval_run.params_path.parent /
                       ("confusion_matrix_normalized.png" if state.eval_normalized else "confusion_matrix.png")
                       if state.eval_run and state.eval_report else None)
        if matrix_path != self.matrix_image_path:
            self.matrix_image_path = matrix_path
            self.confusion_chart = QPixmap(str(matrix_path)) if matrix_path else QPixmap()
        if not self.confusion_chart.isNull():
            self.matrix_view.setPixmap(self.confusion_chart.scaled(
                self.matrix_view.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        else:
            self.matrix_view.setText("Awaiting evaluation")

    def create_chart(self, curve: CurveData, name: str) -> QPixmap:
        """Render prepared coordinates into an owned image on the GUI thread."""
        if not curve.x:
            return QPixmap()
        xlabel, ylabel = curve.xlabel, curve.ylabel
        chart = QChart()
        chart.setTitle(f"{ylabel}-{xlabel} Curve")
        chart.setBackgroundBrush(QColor("#131519"))
        chart.setTitleBrush(QColor("#c6cad4"))
        chart.legend().setLabelColor(QColor("#c6cad4"))
        chart.legend().setAlignment(Qt.AlignmentFlag.AlignBottom)
        x_axis, y_axis = QValueAxis(), QValueAxis()
        x_axis.setTitleText(xlabel)
        y_axis.setTitleText(ylabel)
        for axis in (x_axis, y_axis):
            axis.setRange(0, 1)
            axis.setLabelFormat("%.1f")
            axis.setLabelsColor(QColor("#a1a7b4"))
            axis.setTitleBrush(QColor("#a1a7b4"))
            axis.setGridLineColor(QColor("#2c3039"))
            axis.setLinePenColor(QColor("#505663"))
        chart.addAxis(x_axis, Qt.AlignmentFlag.AlignBottom)
        chart.addAxis(y_axis, Qt.AlignmentFlag.AlignLeft)
        series = QLineSeries()
        series.setName(name)
        series.setPen(QPen(QColor("#58cf8e"), 2))
        series.replace([QPointF(x, y) for x, y in zip(curve.x, curve.y)])
        chart.addSeries(series)
        series.attachAxis(x_axis)
        series.attachAxis(y_axis)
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
