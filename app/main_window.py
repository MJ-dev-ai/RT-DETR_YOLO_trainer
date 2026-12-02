from dataclasses import dataclass, field
from enum import Enum, auto
import csv
import json
import os
from logging import Logger
from pathlib import Path
import shutil
import signal
import sys

import yaml
from PySide6.QtCore import QEvent, QPointF, QProcess, QProcessEnvironment, QTimer, Qt
from PySide6.QtGui import QImageReader, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGroupBox,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
    QFileDialog,
)

from app.training_dashboard import TrainingDashboard
from app.console_output import ConsoleOutput
from app.ui_main_window import Ui_MainWindow
from config import config
from src.core.training_config import (
    RunConfig, TrainOptions, inspect_dataset, prepare_output_root, prepare_training,
    read_predict_names, save_run_config,
)
from src.core.training_metrics import TrainingMetrics, calculate_metrics, read_metrics
from src.train.training_process import TrainingProcess


class ProcessStatus(Enum):
    """Execution transitions reported by process callbacks and user actions."""

    IDLE = auto()
    STARTING = auto()
    RUNNING = auto()
    STOPPING = auto()
    COMPLETED = auto()
    STOPPED = auto()
    FAILED = auto()


@dataclass
class UiState:
    """Selected inputs and execution state owned by the window, without widgets."""

    dataset_path: Path | None = None
    selected_dataset_path: Path | None = None
    dataset_ready: bool = False
    dataset_error: str = ""
    annotation_paths: dict[str, Path] = field(default_factory=dict)
    class_names: list[str] = field(default_factory=list)
    available_splits: set[str] = field(default_factory=set)
    train_model_path: Path | None = None
    eval_model_path: Path | None = None
    train_weights_ready: bool = False
    eval_weights_ready: bool = False
    weight_mode: int = 0
    eval_split: str = ""
    train_status: ProcessStatus = ProcessStatus.IDLE
    eval_status: ProcessStatus = ProcessStatus.IDLE
    predict_status: ProcessStatus = ProcessStatus.IDLE
    output_root: str = str(config.OUTPUT_ROOT)
    output_error: str = ""
    eval_run: RunConfig | None = None
    eval_report: dict = field(default_factory=dict)
    eval_metrics: dict = field(default_factory=dict)
    eval_curve: int = 0
    eval_class: int = 0
    eval_normalized: bool = True
    predict_model_path: Path | None = None
    predict_weights_ready: bool = False
    predict_data_path: Path | None = None
    predict_class_names: list[str] = field(default_factory=list)
    predict_data_error: str = ""
    predict_run: RunConfig | None = None
    predict_files: list[Path] = field(default_factory=list)
    predict_selected: list[int] = field(default_factory=list)
    predict_index: int = -1
    predict_view_mode: int = 0
    predict_results: dict[str, dict] = field(default_factory=dict)
    predict_names: list[str] = field(default_factory=list)
    notice: str = ""
    execution_task: str = ""
    execution_message: str = "●  대기 중"
    close_requested: bool = False
    stop_pending: bool = False

    @property
    def busy(self) -> bool:
        active = (ProcessStatus.STARTING, ProcessStatus.RUNNING, ProcessStatus.STOPPING)
        return self.stop_pending or any(status in active for status in
                                        (self.train_status, self.eval_status, self.predict_status))

    @property
    def can_train(self) -> bool:
        return (not self.busy and bool(self.output_root.strip()) and not self.output_error
                and self.dataset_ready
                and {"train", "val"}.issubset(self.available_splits)
                and (self.weight_mode == 0
                     or self.weight_mode in (2, 3) and self.train_weights_ready))

    @property
    def can_eval(self) -> bool:
        return (not self.busy and bool(self.output_root.strip()) and not self.output_error
                and self.dataset_ready
                and self.eval_split in self.available_splits and self.eval_weights_ready)

    @property
    def can_predict(self) -> bool:
        return (not self.busy and bool(self.output_root.strip()) and not self.output_error
                and self.predict_weights_ready
                and bool(self.predict_files) and bool(self.predict_class_names)
                and not self.predict_data_error)


class MainWindow(QMainWindow):
    """Own UI state and process resources; render state through Designer widgets."""

    def __init__(self, logger: Logger) -> None:
        super().__init__()
        self.logger = logger
        self.state = UiState()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.connect_ui()
        self.initialize()
        self.training_dashboard = TrainingDashboard(self)
        self.eval_curve_chart = self.training_dashboard._chart(
            self.evalCurveCanvas, "Evaluation curves",
            [("curve", "All classes", "#58cf8e", False)], True,
        )
        self.evalCurveCanvas.layout().itemAt(0).widget().setMinimumHeight(80)
        layout = self.evalConfusionCanvas.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().hide()
        self.eval_matrix_view = QLabel("Awaiting evaluation")
        self.eval_matrix_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.eval_matrix_view.setMinimumSize(1, 1)
        self.eval_matrix_view.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.predictImageViewer.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        layout.addWidget(self.eval_matrix_view)
        self.eval_matrix_view.installEventFilter(self)
        self.predictImageViewer.installEventFilter(self)
        self.preview_image_path: Path | None = None
        self.preview_pixmap = QPixmap()
        self.matrix_image_path: Path | None = None
        self.matrix_pixmap = QPixmap()
        self.rendered_eval = None
        self.rendered_predictions = None
        self.update_ui_state()

        self.fullscreen_shortcut = QShortcut(QKeySequence("F11"), self)
        self.fullscreen_shortcut.activated.connect(self.toggle_fullscreen)
        self.exit_fullscreen_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        self.exit_fullscreen_shortcut.activated.connect(self.exit_fullscreen)

    def connect_ui(self) -> None:
        self.central_widget: QWidget = self.ui.centralWidget
        self.appTitle: QLabel = self.ui.appTitle
        self.subtitleLabel: QLabel = self.ui.subtitleLabel
        self.globalStatusLabel: QLabel = self.ui.globalStatusLabel
        self.hud_dataset: QLabel = self.ui.hudDatasetValue
        self.hud_train_weights: QLabel = self.ui.hudTrainWeightsValue
        self.hud_eval_weights: QLabel = self.ui.hudEvalWeightsValue
        self.datasetGroup: QGroupBox = self.ui.datasetGroup
        self.datasetPathEdit: QLineEdit = self.ui.datasetPathEdit
        self.browseDatasetButton: QPushButton = self.ui.browseDatasetButton
        self.rescanDatasetButton: QPushButton = self.ui.rescanDatasetButton
        self.datasetSplitStatusLabel: QLabel = self.ui.datasetSplitStatusLabel
        self.datasetClassesLabel: QLabel = self.ui.datasetClassesLabel
        self.datasetAnnotationStatusLabel: QLabel = self.ui.datasetAnnotationStatusLabel
        self.workflowTabs: QTabWidget = self.ui.workflowTabs
        self.trainTab: QWidget = self.ui.trainTab
        self.trainSplitter: QSplitter = self.ui.trainSplitter
        self.trainSettingsScroll: QScrollArea = self.ui.trainSettingsScroll
        self.trainSettings: QWidget = self.ui.trainSettings
        self.trainModelGroup: QGroupBox = self.ui.trainModelGroup
        self.trainBackboneComboLabel: QLabel = self.ui.trainBackboneComboLabel
        self.trainBackboneCombo: QComboBox = self.ui.trainBackboneCombo
        self.trainTeacherComboLabel: QLabel = self.ui.trainTeacherComboLabel
        self.trainTeacherCombo: QComboBox = self.ui.trainTeacherCombo
        self.trainWeightModeComboLabel: QLabel = self.ui.trainWeightModeComboLabel
        self.trainWeightModeCombo: QComboBox = self.ui.trainWeightModeCombo
        self.trainWeightsEdit: QLineEdit = self.ui.trainWeightsEdit
        self.trainBrowseWeightsButton: QPushButton = self.ui.trainBrowseWeightsButton
        self.trainParametersGroup: QGroupBox = self.ui.trainParametersGroup
        self.trainEpochsSpinLabel: QLabel = self.ui.trainEpochsSpinLabel
        self.trainEpochsSpin: QSpinBox = self.ui.trainEpochsSpin
        self.trainBatchSpinLabel: QLabel = self.ui.trainBatchSpinLabel
        self.trainBatchSpin: QSpinBox = self.ui.trainBatchSpin
        self.trainWorkersSpinLabel: QLabel = self.ui.trainWorkersSpinLabel
        self.trainWorkersSpin: QSpinBox = self.ui.trainWorkersSpin
        self.trainImageSizeSpinLabel: QLabel = self.ui.trainImageSizeSpinLabel
        self.trainImageSizeSpin: QSpinBox = self.ui.trainImageSizeSpin
        self.trainSeedSpinLabel: QLabel = self.ui.trainSeedSpinLabel
        self.trainSeedSpin: QSpinBox = self.ui.trainSeedSpin
        self.trainDeviceComboLabel: QLabel = self.ui.trainDeviceComboLabel
        self.trainDeviceCombo: QComboBox = self.ui.trainDeviceCombo
        self.trainOptimizerComboLabel: QLabel = self.ui.trainOptimizerComboLabel
        self.trainOptimizerCombo: QComboBox = self.ui.trainOptimizerCombo
        self.trainLrSpinLabel: QLabel = self.ui.trainLrSpinLabel
        self.trainLrSpin: QDoubleSpinBox = self.ui.trainLrSpin
        self.trainBackboneLrSpinLabel: QLabel = self.ui.trainBackboneLrSpinLabel
        self.trainBackboneLrSpin: QDoubleSpinBox = self.ui.trainBackboneLrSpin
        self.trainWeightDecaySpinLabel: QLabel = self.ui.trainWeightDecaySpinLabel
        self.trainWeightDecaySpin: QDoubleSpinBox = self.ui.trainWeightDecaySpin
        self.trainSchedulerComboLabel: QLabel = self.ui.trainSchedulerComboLabel
        self.trainSchedulerCombo: QComboBox = self.ui.trainSchedulerCombo
        self.trainWarmupSpinLabel: QLabel = self.ui.trainWarmupSpinLabel
        self.trainWarmupSpin: QSpinBox = self.ui.trainWarmupSpin
        self.trainAmpCheck: QCheckBox = self.ui.trainAmpCheck
        self.trainEmaCheck: QCheckBox = self.ui.trainEmaCheck
        self.trainAugmentationCheck: QCheckBox = self.ui.trainAugmentationCheck
        self.trainAdvancedButton: QPushButton = self.ui.trainAdvancedButton
        self.trainOutputGroup: QGroupBox = self.ui.trainOutputGroup
        self.trainRunNameEdit: QLineEdit = self.ui.trainRunNameEdit
        self.trainOutputRootEdit: QLineEdit = self.ui.trainOutputRootEdit
        self.trainOutputBrowseButton: QPushButton = self.ui.trainOutputBrowseButton
        self.trainDashboard: QWidget = self.ui.trainDashboard
        self.trainRunButton: QPushButton = self.ui.trainRunButton
        self.trainStopButton: QPushButton = self.ui.trainStopButton
        self.trainEpochCard: QFrame = self.ui.trainEpochCard
        self.trainEpochCardTitle: QLabel = self.ui.trainEpochCardTitle
        self.trainEpochCardValue: QLabel = self.ui.trainEpochCardValue
        self.trainLossCard: QFrame = self.ui.trainLossCard
        self.trainLossCardTitle: QLabel = self.ui.trainLossCardTitle
        self.trainLossCardValue: QLabel = self.ui.trainLossCardValue
        self.trainMapCard: QFrame = self.ui.trainMapCard
        self.trainMapCardTitle: QLabel = self.ui.trainMapCardTitle
        self.trainMapCardValue: QLabel = self.ui.trainMapCardValue
        self.trainEtaCard: QFrame = self.ui.trainEtaCard
        self.trainEtaCardTitle: QLabel = self.ui.trainEtaCardTitle
        self.trainEtaCardValue: QLabel = self.ui.trainEtaCardValue
        self.trainProgressBar: QProgressBar = self.ui.trainProgressBar
        self.trainDashboardTabs: QTabWidget = self.ui.trainDashboardTabs
        self.trainChartsTab: QWidget = self.ui.trainChartsTab
        self.trainLossChart: QFrame = self.ui.trainLossChart
        self.trainLossChartTitle: QLabel = self.ui.trainLossChartTitle
        self.trainLossChartHint: QLabel = self.ui.trainLossChartHint
        self.trainMetricsChart: QFrame = self.ui.trainMetricsChart
        self.trainMetricsChartTitle: QLabel = self.ui.trainMetricsChartTitle
        self.trainMetricsChartHint: QLabel = self.ui.trainMetricsChartHint
        self.trainHistoryTab: QWidget = self.ui.trainHistoryTab
        self.trainHistoryTable: QTableWidget = self.ui.trainHistoryTable
        self.trainConfigTab: QWidget = self.ui.trainConfigTab
        self.trainConfigPreview: QPlainTextEdit = self.ui.trainConfigPreview
        self.trainConsoleGroup: QGroupBox = self.ui.trainConsoleGroup
        self.trainConsoleEdit: QPlainTextEdit = self.ui.trainConsoleEdit
        self.evalTab: QWidget = self.ui.evalTab
        self.evalSplitter: QSplitter = self.ui.evalSplitter
        self.evalSettingsScroll: QScrollArea = self.ui.evalSettingsScroll
        self.evalSettings: QWidget = self.ui.evalSettings
        self.evalModelGroup: QGroupBox = self.ui.evalModelGroup
        self.evalWeightsEdit: QLineEdit = self.ui.evalWeightsEdit
        self.evalBrowseWeightsButton: QPushButton = self.ui.evalBrowseWeightsButton
        self.evalBackboneComboLabel: QLabel = self.ui.evalBackboneComboLabel
        self.evalBackboneCombo: QComboBox = self.ui.evalBackboneCombo
        self.evalParametersGroup: QGroupBox = self.ui.evalParametersGroup
        self.evalSplitComboLabel: QLabel = self.ui.evalSplitComboLabel
        self.evalSplitCombo: QComboBox = self.ui.evalSplitCombo
        self.evalBatchSpinLabel: QLabel = self.ui.evalBatchSpinLabel
        self.evalBatchSpin: QSpinBox = self.ui.evalBatchSpin
        self.evalWorkersSpinLabel: QLabel = self.ui.evalWorkersSpinLabel
        self.evalWorkersSpin: QSpinBox = self.ui.evalWorkersSpin
        self.evalImageSizeSpinLabel: QLabel = self.ui.evalImageSizeSpinLabel
        self.evalImageSizeSpin: QSpinBox = self.ui.evalImageSizeSpin
        self.evalSeedSpinLabel: QLabel = self.ui.evalSeedSpinLabel
        self.evalSeedSpin: QSpinBox = self.ui.evalSeedSpin
        self.evalDeviceComboLabel: QLabel = self.ui.evalDeviceComboLabel
        self.evalDeviceCombo: QComboBox = self.ui.evalDeviceCombo
        self.evalConfSpinLabel: QLabel = self.ui.evalConfSpinLabel
        self.evalConfSpin: QDoubleSpinBox = self.ui.evalConfSpin
        self.evalIouSpinLabel: QLabel = self.ui.evalIouSpinLabel
        self.evalIouSpin: QDoubleSpinBox = self.ui.evalIouSpin
        self.evalThresholdHint: QLabel = self.ui.evalThresholdHint
        self.evalOutputGroup: QGroupBox = self.ui.evalOutputGroup
        self.evalRunNameEdit: QLineEdit = self.ui.evalRunNameEdit
        self.evalOutputRootEdit: QLineEdit = self.ui.evalOutputRootEdit
        self.evalOutputBrowseButton: QPushButton = self.ui.evalOutputBrowseButton
        self.evalExportButton: QPushButton = self.ui.evalExportButton
        self.evalDashboard: QWidget = self.ui.evalDashboard
        self.evalRunButton: QPushButton = self.ui.evalRunButton
        self.evalStopButton: QPushButton = self.ui.evalStopButton
        self.evalMapCard: QFrame = self.ui.evalMapCard
        self.evalMapCardTitle: QLabel = self.ui.evalMapCardTitle
        self.evalMapCardValue: QLabel = self.ui.evalMapCardValue
        self.evalPrecisionCard: QFrame = self.ui.evalPrecisionCard
        self.evalPrecisionCardTitle: QLabel = self.ui.evalPrecisionCardTitle
        self.evalPrecisionCardValue: QLabel = self.ui.evalPrecisionCardValue
        self.evalRecallCard: QFrame = self.ui.evalRecallCard
        self.evalRecallCardTitle: QLabel = self.ui.evalRecallCardTitle
        self.evalRecallCardValue: QLabel = self.ui.evalRecallCardValue
        self.evalF1Card: QFrame = self.ui.evalF1Card
        self.evalF1CardTitle: QLabel = self.ui.evalF1CardTitle
        self.evalF1CardValue: QLabel = self.ui.evalF1CardValue
        self.evalProgressBar: QProgressBar = self.ui.evalProgressBar
        self.evalDashboardTabs: QTabWidget = self.ui.evalDashboardTabs
        self.evalPerformanceTab: QWidget = self.ui.evalPerformanceTab
        self.evalPerformanceTable: QTableWidget = self.ui.evalPerformanceTable
        self.evalCurvesTab: QWidget = self.ui.evalCurvesTab
        self.evalCurveTypeCombo: QComboBox = self.ui.evalCurveTypeCombo
        self.evalCurveClassCombo: QComboBox = self.ui.evalCurveClassCombo
        self.evalCurveCanvas: QFrame = self.ui.evalCurveCanvas
        self.evalCurveCanvasTitle: QLabel = self.ui.evalCurveCanvasTitle
        self.evalCurveCanvasHint: QLabel = self.ui.evalCurveCanvasHint
        self.evalConfusionTab: QWidget = self.ui.evalConfusionTab
        self.evalNormalizeMatrixCheck: QCheckBox = self.ui.evalNormalizeMatrixCheck
        self.evalConfusionCanvas: QFrame = self.ui.evalConfusionCanvas
        self.evalConfusionCanvasTitle: QLabel = self.ui.evalConfusionCanvasTitle
        self.evalConfusionCanvasHint: QLabel = self.ui.evalConfusionCanvasHint
        self.evalConfigTab: QWidget = self.ui.evalConfigTab
        self.evalConfigPreview: QPlainTextEdit = self.ui.evalConfigPreview
        self.evalConsoleGroup: QGroupBox = self.ui.evalConsoleGroup
        self.evalConsoleEdit: QPlainTextEdit = self.ui.evalConsoleEdit
        self.predictTab: QWidget = self.ui.predictTab
        self.predictSplitter: QSplitter = self.ui.predictSplitter
        self.predictSettingsScroll: QScrollArea = self.ui.predictSettingsScroll
        self.predictSettings: QWidget = self.ui.predictSettings
        self.predictModelGroup: QGroupBox = self.ui.predictModelGroup
        self.predictWeightsEdit: QLineEdit = self.ui.predictWeightsEdit
        self.predictBrowseWeightsButton: QPushButton = self.ui.predictBrowseWeightsButton
        self.predictBackboneComboLabel: QLabel = self.ui.predictBackboneComboLabel
        self.predictBackboneCombo: QComboBox = self.ui.predictBackboneCombo
        self.predictImageSizeSpinLabel: QLabel = self.ui.predictImageSizeSpinLabel
        self.predictImageSizeSpin: QSpinBox = self.ui.predictImageSizeSpin
        self.predictDeviceComboLabel: QLabel = self.ui.predictDeviceComboLabel
        self.predictDeviceCombo: QComboBox = self.ui.predictDeviceCombo
        self.predictConfSpinLabel: QLabel = self.ui.predictConfSpinLabel
        self.predictConfSpin: QDoubleSpinBox = self.ui.predictConfSpin
        self.predictFilesGroup: QGroupBox = self.ui.predictFilesGroup
        self.predictAddFilesButton: QPushButton = self.ui.predictAddFilesButton
        self.predictAddFolderButton: QPushButton = self.ui.predictAddFolderButton
        self.predictFilesList: QListWidget = self.ui.predictFilesList
        self.predictFileCountLabel: QLabel = self.ui.predictFileCountLabel
        self.predictRemoveFilesButton: QPushButton = self.ui.predictRemoveFilesButton
        self.predictClearFilesButton: QPushButton = self.ui.predictClearFilesButton
        self.predictExportButton: QPushButton = self.ui.predictExportButton
        self.predictOutputRootEdit: QLineEdit = self.ui.predictOutputRootEdit
        self.predictOutputBrowseButton: QPushButton = self.ui.predictOutputBrowseButton
        self.predictDashboard: QWidget = self.ui.predictDashboard
        self.predictRunButton: QPushButton = self.ui.predictRunButton
        self.predictStopButton: QPushButton = self.ui.predictStopButton
        self.predictProcessedCard: QFrame = self.ui.predictProcessedCard
        self.predictProcessedCardTitle: QLabel = self.ui.predictProcessedCardTitle
        self.predictProcessedCardValue: QLabel = self.ui.predictProcessedCardValue
        self.predictTotalCard: QFrame = self.ui.predictTotalCard
        self.predictTotalCardTitle: QLabel = self.ui.predictTotalCardTitle
        self.predictTotalCardValue: QLabel = self.ui.predictTotalCardValue
        self.predictClassesCard: QFrame = self.ui.predictClassesCard
        self.predictClassesCardTitle: QLabel = self.ui.predictClassesCardTitle
        self.predictClassesCardValue: QLabel = self.ui.predictClassesCardValue
        self.predictLatencyCard: QFrame = self.ui.predictLatencyCard
        self.predictLatencyCardTitle: QLabel = self.ui.predictLatencyCardTitle
        self.predictLatencyCardValue: QLabel = self.ui.predictLatencyCardValue
        self.predictProgressBar: QProgressBar = self.ui.predictProgressBar
        self.predictPreviousButton: QPushButton = self.ui.predictPreviousButton
        self.predictCurrentFileLabel: QLabel = self.ui.predictCurrentFileLabel
        self.predictPositionLabel: QLabel = self.ui.predictPositionLabel
        self.predictNextButton: QPushButton = self.ui.predictNextButton
        self.predictViewModeCombo: QComboBox = self.ui.predictViewModeCombo
        self.predictFitButton: QPushButton = self.ui.predictFitButton
        self.predictImageViewer: QLabel = self.ui.predictImageViewer
        self.predictResultsTabs: QTabWidget = self.ui.predictResultsTabs
        self.predictImageResultsTab: QWidget = self.ui.predictImageResultsTab
        self.predictDetectionsTable: QTableWidget = self.ui.predictDetectionsTable
        self.predictCoordinatesLabel: QLabel = self.ui.predictCoordinatesLabel
        self.predictTotalsTab: QWidget = self.ui.predictTotalsTab
        self.predictClassTotalsTable: QTableWidget = self.ui.predictClassTotalsTable
        self.predictTotalsHint: QLabel = self.ui.predictTotalsHint
        self.predictConsoleTab: QWidget = self.ui.predictConsoleTab
        self.predictConsoleEdit: QPlainTextEdit = self.ui.predictConsoleEdit
        self.status_bar: QStatusBar = self.ui.statusBar

        self.trainBrowseWeightsButton.clicked.connect(self.on_train_browse_weights_btn)
        self.browseDatasetButton.clicked.connect(self.on_browse_dataset_btn)
        self.rescanDatasetButton.clicked.connect(
            lambda: self.on_browse_dataset_btn(rescan=True)
        )
        self.trainRunButton.clicked.connect(self.on_train_run)
        self.trainStopButton.clicked.connect(self.on_train_stop)
        self.evalBrowseWeightsButton.clicked.connect(self.on_eval_browse_weights_btn)
        self.evalRunButton.clicked.connect(lambda: self.on_inference_run("eval"))
        self.evalStopButton.clicked.connect(lambda: self.on_inference_stop("eval"))
        self.predictDataPathEdit = self.ui.predictDataPathEdit
        self.predictBrowseDataButton = self.ui.predictBrowseDataButton
        self.predictBrowseDataButton.clicked.connect(self.on_predict_browse_data)
        self.predictRunButton.clicked.connect(lambda: self.on_inference_run("predict"))
        self.predictStopButton.clicked.connect(lambda: self.on_inference_stop("predict"))
        for mode in ("train", "eval", "predict"):
            getattr(self, f"{mode}OutputBrowseButton").clicked.connect(self.on_browse_output)
        self.evalExportButton.clicked.connect(lambda: self.on_export_results("eval"))
        self.predictExportButton.clicked.connect(lambda: self.on_export_results("predict"))
        self.predictBrowseWeightsButton.clicked.connect(
            lambda: self.on_eval_browse_weights_btn(mode="predict")
        )
        self.predictAddFilesButton.clicked.connect(lambda: self.on_predict_files("add"))
        self.predictAddFolderButton.clicked.connect(lambda: self.on_predict_files("folder"))
        self.predictRemoveFilesButton.clicked.connect(lambda: self.on_predict_files("remove"))
        self.predictClearFilesButton.clicked.connect(lambda: self.on_predict_files("clear"))
        self.predictFilesList.itemSelectionChanged.connect(
            lambda: setattr(self.state, "predict_selected",
                            [self.predictFilesList.row(item)
                             for item in self.predictFilesList.selectedItems()])
        )
        self.predictFilesList.itemSelectionChanged.connect(self.update_ui_state)
        self.predictFilesList.currentRowChanged.connect(
            lambda index: setattr(self.state, "predict_index", index)
        )
        self.predictFilesList.currentRowChanged.connect(self.update_ui_state)
        self.predictPreviousButton.clicked.connect(
            lambda: self.predictFilesList.setCurrentRow(max(0, self.state.predict_index - 1))
        )
        self.predictPreviousButton.clicked.connect(self.update_ui_state)
        self.predictNextButton.clicked.connect(
            lambda: self.predictFilesList.setCurrentRow(
                min(len(self.state.predict_files) - 1, self.state.predict_index + 1))
        )
        self.predictNextButton.clicked.connect(self.update_ui_state)
        self.predictFitButton.clicked.connect(self.update_ui_state)
        for combo, field_name in (
            (self.evalCurveTypeCombo, "eval_curve"),
            (self.evalCurveClassCombo, "eval_class"),
            (self.predictViewModeCombo, "predict_view_mode"),
        ):
            combo.currentIndexChanged.connect(
                lambda value, name=field_name: setattr(self.state, name, value)
            )
            combo.currentIndexChanged.connect(self.update_ui_state)
        self.evalNormalizeMatrixCheck.toggled.connect(
            lambda value: setattr(self.state, "eval_normalized", value)
        )
        self.evalNormalizeMatrixCheck.toggled.connect(self.update_ui_state)
        for edit in (self.trainOutputRootEdit, self.evalOutputRootEdit,
                     self.predictOutputRootEdit):
            edit.textChanged.connect(
                lambda value: setattr(self.state, "output_root", value)
            )
            edit.textChanged.connect(lambda: setattr(self.state, "output_error", ""))
            edit.textChanged.connect(self.update_ui_state)
            edit.editingFinished.connect(
                lambda: self.on_browse_output(folder=self.state.output_root)
            )
        self.trainWeightModeCombo.currentIndexChanged.connect(
            lambda mode: setattr(self.state, "weight_mode", mode)
        )
        self.trainWeightModeCombo.currentIndexChanged.connect(self.update_ui_state)
        self.evalSplitCombo.currentTextChanged.connect(
            lambda split: setattr(self.state, "eval_split", split)
        )
        self.evalSplitCombo.currentTextChanged.connect(self.update_ui_state)

    def initialize(self) -> None:
        self.last_browse_folder = config.ROOT_PATH
        self.state.weight_mode = self.trainWeightModeCombo.currentIndex()
        self.state.eval_split = ""
        self.datasetPathEdit.setReadOnly(True)
        self.trainWeightsEdit.setReadOnly(True)
        self.evalWeightsEdit.setReadOnly(True)
        self.predictWeightsEdit.setReadOnly(True)
        self.predictFilesList.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.train_process = TrainingProcess()
        self.train_console_output: ConsoleOutput | None = None
        self.process_timer = QTimer(self)
        self.process_timer.setInterval(100)
        self.process_timer.timeout.connect(self.poll_train_process)
        self.train_timer = QTimer(self)
        self.train_timer.setInterval(20_000)
        self.train_timer.timeout.connect(self.update_train_dashboard)
        self.train_console_path: Path | None = None
        self.train_metrics_path: Path | None = None
        self.trainStopButton.setText("■ Stop")
        self.eval_process = QProcess(self)
        self.predict_process = QProcess(self)
        self.eval_console_output: ConsoleOutput | None = None
        self.predict_console_output: ConsoleOutput | None = None
        self.predict_output_buffer = b""
        self.inference_stop_process = QProcess(self)
        self.inference_stop_process.setStandardInputFile(QProcess.nullDevice())
        self.inference_stop_timer = QTimer(self)
        self.inference_stop_timer.setSingleShot(True)
        self.inference_stop_timer.setInterval(1500)
        self.inference_stop_timer.timeout.connect(self.inference_stop_process.kill)
        self.inference_stop_process.finished.connect(self.inference_stop_timer.stop)
        self.inference_stop_process.finished.connect(
            lambda code, status: self.on_inference_finished("stop", code, status)
        )
        self.inference_stop_process.errorOccurred.connect(
            lambda error: self.on_inference_error("stop", error)
        )
        for mode, process in (("eval", self.eval_process), ("predict", self.predict_process)):
            process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
            process.stateChanged.connect(
                lambda value, mode=mode: self.on_inference_process_state_changed(mode, value)
            )
            process.finished.connect(
                lambda code, status, mode=mode: self.on_inference_finished(mode, code, status)
            )
            process.errorOccurred.connect(
                lambda error, mode=mode: self.on_inference_error(mode, error)
            )
            process.readyReadStandardOutput.connect(
                lambda mode=mode: self.on_inference_output(mode)
            )
        # Dataset details now live in the HUD; keep the picker to one compact row.
        for label in (self.datasetSplitStatusLabel, self.datasetClassesLabel,
                      self.datasetAnnotationStatusLabel):
            label.hide()
        for splitter in (self.trainSplitter, self.ui.evalSplitter, self.ui.predictSplitter):
            splitter.setChildrenCollapsible(False)
            splitter.setStretchFactor(0, 0)
            splitter.setStretchFactor(1, 1)
            splitter.setSizes([300, 1100])
        self.ui.evalOverviewSplitter.setStretchFactor(0, 2)
        self.ui.evalOverviewSplitter.setStretchFactor(1, 1)
        self.ui.evalOverviewSplitter.setSizes([340, 180])
        self.evalPerformanceTable.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.update_ui_state()

    def toggle_fullscreen(self) -> None:
        """Switch between full screen and a maximized window."""
        if self.isFullScreen():
            self.showMaximized()
        else:
            self.showFullScreen()

    def exit_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showMaximized()

    def on_train_browse_weights_btn(self) -> None:
        """Select a checkpoint for fine-tuning; resume remains an explicit choice."""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select RT-DETRv4 Model file", str(self.last_browse_folder),
            "Model Files (*.pt *.pth);;All Files (*)",
        )
        if not filename:
            return
        selected = Path(filename)
        self.state.train_model_path = None
        self.state.train_weights_ready = False
        if not selected.is_file():
            self.state.notice = f"가중치 파일 없음: {selected}"
            self.logger.warning("Checkpoint file not found: %s", selected)
            self.update_ui_state()
            return
        self.state.train_model_path = selected
        self.state.train_weights_ready = True
        self.last_browse_folder = selected.parent
        if self.state.weight_mode != 2:
            self.trainWeightModeCombo.setCurrentIndex(3)
        self.state.notice = f"가중치 파일 선택: {selected.name}"
        self.update_ui_state()

    def on_browse_dataset_btn(self, *, rescan: bool = False) -> None:
        """Validate dataset paths and names; clear stale state on a new selection."""
        folder = (str(self.state.selected_dataset_path)
                  if rescan and self.state.selected_dataset_path else "")
        if not rescan:
            folder = QFileDialog.getExistingDirectory(
                self, "Select dataset folder", str(self.last_browse_folder)
            )
        if not folder:
            return
        selected = Path(folder)
        self.last_browse_folder = selected
        self.state.selected_dataset_path = selected
        self.state.dataset_ready = False
        self.state.dataset_error = "Checking dataset"
        self.state.available_splits.clear()
        self.state.eval_split = ""
        self.state.dataset_path = None
        self.state.annotation_paths = {}
        self.state.class_names = []
        self.update_ui_state()

        try:
            names, annotation_paths = inspect_dataset(selected)
            splits = list(annotation_paths)
        except (OSError, ValueError, yaml.YAMLError) as error:
            message = f"데이터셋 선택 실패: {error}"
            self.state.dataset_error = message
            self.state.notice = message
            self.logger.warning("Dataset selection failed (%s): %s", selected, error)
            self.update_ui_state()
            return

        self.state.dataset_path = selected
        self.state.annotation_paths = annotation_paths
        self.state.class_names = names
        self.state.dataset_ready = True
        self.state.dataset_error = ""
        self.state.available_splits = set(splits)
        eval_splits = [split for split in ("val", "test") if split in splits]
        self.state.eval_split = eval_splits[0] if eval_splits else ""
        self.state.notice = "데이터셋 경로 확인 완료"
        self.update_ui_state()

    def on_train_run(self) -> None:
        """Collect widget values; shared application code prepares and starts the run."""
        self.refresh_input_state()
        self.update_ui_state()
        if not self.state.can_train:
            return
        if not self.on_browse_output(folder=self.state.output_root):
            return
        self.state.train_status = ProcessStatus.STARTING
        self.state.execution_task = "train"
        self.state.execution_message = "학습 시작 중"
        self.update_ui_state()
        try:
            options = TrainOptions(
                dataset=self.state.dataset_path, class_names=self.state.class_names,
                annotations=self.state.annotation_paths,
                backbone=self.trainBackboneCombo.currentText(),
                teacher=self.trainTeacherCombo.currentText(),
                weight_mode=self.state.weight_mode,
                weights=self.state.train_model_path,
                device=self.trainDeviceCombo.currentText(), seed=self.trainSeedSpin.value(),
                epochs=self.trainEpochsSpin.value(), image_size=self.trainImageSizeSpin.value(),
                amp=self.trainAmpCheck.isChecked(), ema=self.trainEmaCheck.isChecked(),
                batch_size=self.trainBatchSpin.value(), workers=self.trainWorkersSpin.value(),
                optimizer=self.trainOptimizerCombo.currentText(), lr=self.trainLrSpin.value(),
                backbone_lr=self.trainBackboneLrSpin.value(),
                weight_decay=self.trainWeightDecaySpin.value(),
                scheduler=self.trainSchedulerCombo.currentText(),
                warmup=self.trainWarmupSpin.value(),
                augmentation=self.trainAugmentationCheck.isChecked(),
                run_name=self.trainRunNameEdit.text(),
                runs=str(Path(self.state.output_root) / config.RUNS_FOLDER / "train"),
                logs=str(Path(self.state.output_root) / config.LOGS_FOLDER / "train"),
            )
            run = prepare_training(options)
            self.train_console_path = run.console_path
            self.train_metrics_path = run.metrics_path
            self.train_total_epochs = run.epochs
            self.training_dashboard.render(TrainingMetrics([], 0, 0))
            self.trainConsoleEdit.clear()
            self.trainConsoleEdit.setMaximumBlockCount(5000)
            self.trainConsoleEdit.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            self.train_console_output = ConsoleOutput(self.trainConsoleEdit, run.console_path)
            self.trainConfigPreview.setPlainText(
                run.params_path.read_text(encoding="utf-8") + "\n---\n"
                + run.dataset_path.read_text(encoding="utf-8"))
            self.trainProgressBar.setRange(0, run.epochs)
            self.trainProgressBar.setValue(0)
            for card in (self.trainEpochCardValue, self.trainLossCardValue,
                         self.trainMapCardValue, self.trainEtaCardValue):
                card.setText("—")
            self.train_process.start(run)
        except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
            message = f"학습 시작 실패: {error}"
            self.state.notice = message
            self.state.train_status = ProcessStatus.FAILED
            self.state.execution_message = message
            self.trainProgressBar.setFormat("학습 시작 실패")
            self.trainConsoleEdit.appendPlainText(message)
            self.logger.exception("Failed to prepare or start training")
            self.update_ui_state()
            return
        self.process_timer.start()
        self.train_timer.start()
        self.trainProgressBar.setFormat("학습 중 · %v / %m epochs")
        self.state.train_status = ProcessStatus.RUNNING
        self.state.execution_message = "●  학습 중"
        self.update_ui_state()

    def poll_train_process(self) -> None:
        """Update the console and observe completion without owning process mechanics."""
        exit_code = self.train_process.poll()
        self.read_train_console(final=exit_code is not None)
        if exit_code is not None:
            self.on_train_finished(exit_code)

    def read_train_console(self, *, final: bool = False) -> None:
        if self.train_console_output is None:
            return
        try:
            data = self.train_process.read_output()
            if final:
                while data:
                    self.train_console_output.feed(data)
                    data = self.train_process.read_output()
                self.train_console_output.feed(b"", final=True)
            else:
                self.train_console_output.feed(data)
        except OSError as error:
            self.state.notice = f"콘솔 파일 저장 실패: {error}"
            self.logger.error("Failed to read or save console output: %s", error)
            self.update_ui_state()

    def update_train_dashboard(self) -> None:
        try:
            records = read_metrics(self.train_metrics_path)
            self.training_dashboard.render(calculate_metrics(
                records, getattr(self, "train_total_epochs", 0)))
        except (OSError, ValueError, TypeError) as error:
            self.state.notice = f"로그 읽기 실패: {error}"
            self.logger.warning("Failed to read training logs: %s", error)
            self.update_ui_state()

    def on_train_finished(self, exit_code: int) -> None:
        self.process_timer.stop()
        self.train_timer.stop()
        self.update_train_dashboard()
        if self.state.train_status == ProcessStatus.STOPPING:
            self.state.train_status = ProcessStatus.STOPPED
            status = "학습 중지"
        elif exit_code == 0:
            self.state.train_status = ProcessStatus.COMPLETED
            status = "학습 완료"
        else:
            self.state.train_status = ProcessStatus.FAILED
            status = f"학습 실패 (종료 코드 {exit_code}) · 콘솔 로그 확인"
        self.trainProgressBar.setFormat(status)
        self.state.execution_message = status
        self.state.notice = status
        self.refresh_input_state()
        self.update_ui_state()
        if self.state.close_requested:
            self.close()

    def on_train_stop(self) -> None:
        if self.state.train_status != ProcessStatus.RUNNING:
            return
        self.train_process.stop()
        self.train_timer.stop()
        self.state.train_status = ProcessStatus.STOPPING
        self.state.notice = "학습 중지 중"
        self.state.execution_message = "학습 중지 중"
        self.trainProgressBar.setFormat("학습 중지 중")
        self.update_ui_state()
        self.logger.info("Training stop requested")

    def closeEvent(self, event) -> None:
        if self.state.busy:
            event.ignore()
            self.state.close_requested = True
            self.on_train_stop()
            self.on_inference_stop("eval")
            self.on_inference_stop("predict")
            return
        self.train_timer.stop()
        super().closeEvent(event)

    def refresh_input_state(self) -> None:
        """Revalidate selected files at input and execution boundaries, not during rendering."""
        state = self.state
        state.available_splits = {
            split for split, path in state.annotation_paths.items()
            if state.dataset_path is not None and path.is_file()
            and (state.dataset_path / "images" / split).is_dir()
        }
        state.dataset_ready = bool(
            state.dataset_path is not None and state.dataset_path.is_dir()
            and state.class_names and state.available_splits
            and state.available_splits == set(state.annotation_paths)
        )
        if state.dataset_path is not None and not state.dataset_ready:
            state.dataset_error = "Dataset files are missing. Select the dataset again."
        elif state.dataset_ready:
            state.dataset_error = ""
        state.train_weights_ready = (
            state.train_model_path is not None and state.train_model_path.is_file()
        )
        state.eval_weights_ready = (
            state.eval_model_path is not None and state.eval_model_path.is_file()
        )
        state.predict_weights_ready = (
            state.predict_model_path is not None and state.predict_model_path.is_file()
        )
        state.predict_class_names = []
        state.predict_data_error = ""
        if state.predict_data_path is not None:
            try:
                state.predict_class_names = read_predict_names(state.predict_data_path)
            except (OSError, ValueError, yaml.YAMLError) as error:
                state.predict_data_error = f"Class YAML error: {error}"

    def on_predict_browse_data(self) -> None:
        """Select prediction class YAML independently of the training dataset."""
        if self.state.busy:
            return
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select class YAML (data.yaml)", str(self.last_browse_folder),
            "YAML files (*.yaml *.yml)",
        )
        if not filename:
            return
        self.state.predict_data_path = Path(filename).resolve()
        self.last_browse_folder = self.state.predict_data_path.parent
        self.refresh_input_state()
        self.state.notice = self.state.predict_data_error or (
            f"Loaded {len(self.state.predict_class_names)} prediction classes"
        )
        self.update_ui_state()

    def on_browse_output(self, *, folder: str | None = None) -> bool:
        """Commit a selected or typed root and create all six task directories.

        Relative input is resolved from the project root. Cancellation preserves
        state; filesystem errors are displayed and prevent launching a run.
        """
        state = self.state
        if state.busy:
            return False
        if folder is None:
            folder = QFileDialog.getExistingDirectory(
                self, "Select root for logs and runs", state.output_root
            )
            if not folder:
                return False
        state.output_root = folder.strip()
        try:
            if not state.output_root:
                raise ValueError("Select or enter an output root")
            root = (config.ROOT_PATH / Path(state.output_root).expanduser()).resolve()
            prepare_output_root(root)
        except (OSError, ValueError) as error:
            state.output_error = f"Output folder error: {error}"
            state.notice = state.output_error
        else:
            state.output_root = str(root)
            state.output_error = ""
            state.notice = f"Output root: {root}"
        self.update_ui_state()
        return not state.output_error

    def on_predict_files(self, action: str) -> None:
        """Manage the image queue; cancellation preserves the current selection."""
        state = self.state
        if state.busy:
            return
        current = (state.predict_files[state.predict_index]
                   if 0 <= state.predict_index < len(state.predict_files) else None)
        if action in ("add", "folder"):
            extensions = {"." + bytes(value).decode().lower()
                          for value in QImageReader.supportedImageFormats()}
            if action == "add":
                files, _ = QFileDialog.getOpenFileNames(
                    self, "Select images", str(self.last_browse_folder),
                    "Images (" + " ".join("*" + suffix for suffix in sorted(extensions)) + ")"
                )
                candidates = [Path(value) for value in files]
            else:
                folder = QFileDialog.getExistingDirectory(
                    self, "Select image folder", str(self.last_browse_folder)
                )
                if not folder:
                    return
                try:
                    candidates = sorted(Path(folder).rglob("*"))
                except OSError as error:
                    state.notice = f"Cannot read image folder: {error}"
                    self.update_ui_state()
                    return
            for path in candidates:
                path = path.resolve()
                if path.is_file() and path.suffix.lower() in extensions and path not in state.predict_files:
                    state.predict_files.append(path)
                    self.last_browse_folder = path.parent
        elif action == "remove":
            state.predict_files = [path for index, path in enumerate(state.predict_files)
                                   if index not in state.predict_selected]
        elif action == "clear":
            state.predict_files.clear()
        state.predict_results = {str(path): state.predict_results[str(path)]
                                 for path in state.predict_files if str(path) in state.predict_results}
        state.predict_index = (state.predict_files.index(current) if current in state.predict_files
                               else 0 if state.predict_files else -1)
        state.predict_selected = [state.predict_index] if state.predict_index >= 0 else []
        state.notice = f"{len(state.predict_files)} input images"
        self.update_ui_state()

    def on_export_results(self, mode: str) -> None:
        """Export the last run into a new directory without overwriting user files."""
        state = self.state
        run = getattr(state, f"{mode}_run")
        if run is None or state.busy:
            return
        parent = QFileDialog.getExistingDirectory(self, "Export results", str(self.last_browse_folder))
        if not parent:
            return
        destination = Path(parent) / run.params_path.parent.name
        try:
            destination.mkdir(exist_ok=False)
            if mode == "eval":
                source = run.params_path.parent
                for path in source.iterdir():
                    if path.suffix in (".png", ".json", ".yml"):
                        shutil.copy2(path, destination / path.name)
                columns = ("name", "images", "instances", "precision", "recall", "f1", "ap50", "map")
                with (destination / "performance.csv").open("w", newline="", encoding="utf-8-sig") as stream:
                    writer = csv.DictWriter(stream, fieldnames=columns)
                    writer.writeheader()
                    writer.writerows(state.eval_report.get("classes", []))
            else:
                records = []
                for record in state.predict_results.values():
                    exported = dict(record)
                    if record.get("overlay"):
                        image = Path(record["overlay"])
                        shutil.copy2(image, destination / image.name)
                        exported["overlay"] = image.name
                    records.append(exported)
                (destination / "predictions.json").write_text(
                    json.dumps({"names": state.predict_names, "images": records}, ensure_ascii=False,
                               allow_nan=False), encoding="utf-8")
            state.notice = f"Exported to {destination}"
        except (OSError, ValueError) as error:
            state.notice = f"Export failed: {error}"
        self.update_ui_state()

    def eventFilter(self, watched, event) -> bool:
        if event.type() == QEvent.Type.Resize and hasattr(self, "rendered_eval"):
            self.update_ui_state()
        return super().eventFilter(watched, event)

    def on_inference_run(self, mode: str) -> None:
        """Save run inputs and start existing evaluation or Detector code in a child."""
        self.refresh_input_state()
        self.update_ui_state()
        state = self.state
        if not (state.can_eval if mode == "eval" else state.can_predict):
            return
        if not self.on_browse_output(folder=state.output_root):
            return
        if mode == "predict" and any(not path.is_file() for path in state.predict_files):
            state.notice = "An input image is missing. Remove it or select it again."
            self.update_ui_state()
            return
        state.execution_task = mode
        setattr(state, f"{mode}_status", ProcessStatus.STARTING)
        state.execution_message = f"{mode.title()} starting"
        self.update_ui_state()
        try:
            with config.PARAMS_YAML_PATH.open(encoding="utf-8") as stream:
                params = yaml.safe_load(stream)
            if mode == "eval":
                with config.DATASET_YAML_PATH.open(encoding="utf-8") as stream:
                    dataset = yaml.safe_load(stream)
                dataset.update(root=str(state.dataset_path),
                               names=dict(enumerate(state.class_names)),
                               num_classes=len(state.class_names))
                for split in ("train", "val", "test"):
                    dataset[split] = ({"img_folder": f"images/{split}",
                                       "ann_file": str(state.annotation_paths[split].resolve())}
                                      if split in state.annotation_paths else None)
            else:
                dataset = {"names": list(state.predict_class_names),
                           "num_classes": len(state.predict_class_names)}
            prefix = "eval" if mode == "eval" else "predict"
            params["model"]["backbone"] = getattr(self, f"{prefix}BackboneCombo").currentText()
            params["runtime"]["device"] = getattr(self, f"{prefix}DeviceCombo").currentText()
            size = getattr(self, f"{prefix}ImageSizeSpin").value()
            if size < 1:
                raise ValueError("Image size must be positive")
            options = params[mode]
            options["weights"]["rtdetr"] = str(getattr(state, f"{mode}_model_path").resolve())
            options.update(imgsz=size)
            options["output"].update(
                runs=str(Path(state.output_root) / config.RUNS_FOLDER / mode),
                logs=str(Path(state.output_root) / config.LOGS_FOLDER / mode),
            )
            if mode == "eval":
                if self.evalBatchSpin.value() < 1:
                    raise ValueError("Batch size must be positive")
                params["runtime"]["seed"] = self.evalSeedSpin.value()
                options.update(split=state.eval_split,
                               val_conf_threshold=self.evalConfSpin.value(),
                               val_match_iou_threshold=self.evalIouSpin.value())
                options["loader"] = dict(total_batch_size=self.evalBatchSpin.value(),
                                         num_workers=self.evalWorkersSpin.value())
                options["output"]["run_name"] = self.evalRunNameEdit.text()
            else:
                options["conf_threshold"] = self.predictConfSpin.value()
                options["output"]["run_name"] = None
            run = save_run_config(params, dataset, mode)
            setattr(state, f"{mode}_run", run)
            console = getattr(self, f"{mode}ConsoleEdit")
            console.clear()
            console.setMaximumBlockCount(5000)
            setattr(self, f"{mode}_console_output", ConsoleOutput(console, run.console_path))
            if mode == "eval":
                state.eval_report, state.eval_metrics = {}, {}
                state.eval_class = 0
                self.evalConfigPreview.setPlainText(
                    run.params_path.read_text(encoding="utf-8") + "\n---\n"
                    + run.dataset_path.read_text(encoding="utf-8"))
                module = "src.eval.eval_rtdetr"
                extra = []
            else:
                state.predict_results = {}
                state.predict_names = list(state.predict_class_names)
                self.predict_output_buffer = b""
                sources = run.params_path.parent / "sources.json"
                sources.write_text(json.dumps([str(path.resolve()) for path in state.predict_files]),
                                   encoding="utf-8")
                module = "src.core.rtdetr_detector"
                extra = ["--sources", str(sources)]
            process = getattr(self, f"{mode}_process")
            environment = QProcessEnvironment.systemEnvironment()
            for key, value in (("PYTHONIOENCODING", "utf-8"), ("PYTHONUNBUFFERED", "1"),
                               ("RTDETR_PROGRESS", "1"), ("MPLBACKEND", "Agg")):
                environment.insert(key, value)
            process.setProcessEnvironment(environment)
            process.setWorkingDirectory(str(config.CODE_PATH))
            process.start(sys.executable, ["-u", "-m", module, "--params", str(run.params_path),
                                           "--dataset", str(run.dataset_path), *extra])
        except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
            setattr(state, f"{mode}_status", ProcessStatus.FAILED)
            state.execution_message = f"{mode.title()} start failed: {error}"
            state.notice = state.execution_message
            self.logger.exception("Failed to start %s", mode)
        self.update_ui_state()

    def on_inference_process_state_changed(self, mode: str,
                                          process_state: QProcess.ProcessState) -> None:
        if process_state == QProcess.ProcessState.Starting:
            setattr(self.state, f"{mode}_status", ProcessStatus.STARTING)
            self.state.execution_task = mode
            self.state.execution_message = f"{mode.title()} starting"
        elif process_state == QProcess.ProcessState.Running:
            setattr(self.state, f"{mode}_status", ProcessStatus.RUNNING)
            self.state.execution_message = f"{mode.title()} running"
        self.update_ui_state()
        if self.state.close_requested:
            self.on_inference_stop(mode)

    def on_inference_output(self, mode: str, *, final: bool = False) -> None:
        """Drain child output and retain completed prediction records in UI state."""
        data = bytes(getattr(self, f"{mode}_process").readAllStandardOutput())
        console = getattr(self, f"{mode}_console_output")
        if mode == "predict":
            self.predict_output_buffer += data
            lines = self.predict_output_buffer.split(b"\n")
            self.predict_output_buffer = lines.pop()
            if final and self.predict_output_buffer:
                lines.append(self.predict_output_buffer)
                self.predict_output_buffer = b""
            visible = []
            for line in lines:
                # tqdm writes CR progress without a newline on merged stderr.
                # The next stdout record may therefore follow that progress text.
                prefix, marker, payload = line.partition(b"PREDICTION_RESULT ")
                if not marker:
                    visible.append(line + b"\n")
                    continue
                if prefix:
                    visible.append(prefix + b"\n")
                try:
                    record = json.loads(payload)
                    self.state.predict_results[record["source"]] = record
                    message = (f"{Path(record['source']).name}: "
                               + (record["error"] if "error" in record
                                  else f"{len(record.get('labels', []))} detections"))
                    visible.append((message + "\n").encode("utf-8"))
                except (ValueError, KeyError, TypeError) as error:
                    self.state.notice = f"Invalid prediction record: {error}"
            data = b"".join(visible)
        if console is not None:
            try:
                console.feed(data, final=final)
            except OSError as error:
                self.state.notice = f"Cannot write console log: {error}"
        self.update_ui_state()

    def on_inference_finished(self, mode: str, exit_code: int,
                              exit_status: QProcess.ExitStatus) -> None:
        if mode == "stop":
            self.state.stop_pending = False
            if exit_code:
                for process in (self.eval_process, self.predict_process):
                    if process.state() != QProcess.ProcessState.NotRunning:
                        process.kill()
            self.update_ui_state()
            if self.state.close_requested:
                self.close()
            return
        self.on_inference_output(mode, final=True)
        state = self.state
        success = exit_code == 0 and exit_status == QProcess.ExitStatus.NormalExit
        if getattr(state, f"{mode}_status") == ProcessStatus.STOPPING:
            setattr(state, f"{mode}_status", ProcessStatus.STOPPED)
            state.execution_message = f"{mode.title()} stopped"
        else:
            setattr(state, f"{mode}_status", ProcessStatus.COMPLETED if success else ProcessStatus.FAILED)
            state.execution_message = (f"{mode.title()} completed" if success
                                       else f"{mode.title()} failed (exit {exit_code})")
            if success and mode == "predict" and state.predict_run is not None:
                try:
                    output = state.predict_run.params_path.parent / "predictions.jsonl"
                    with output.open(encoding="utf-8") as stream:
                        records = [json.loads(line) for line in stream if line.strip()]
                    results = {record["source"]: record for record in records}
                    expected = {str(path.resolve()) for path in state.predict_files}
                    if len(records) != len(expected) or set(results) != expected:
                        raise ValueError(
                            f"Expected {len(expected)} image results, received {len(records)}"
                        )
                    state.predict_results = results
                    if any("error" in record for record in records):
                        raise ValueError("Some images failed; check the prediction results")
                except (OSError, ValueError, KeyError, TypeError) as error:
                    state.predict_status = ProcessStatus.FAILED
                    state.execution_message = f"Cannot load complete prediction results: {error}"
            if success and mode == "eval" and state.eval_run is not None:
                try:
                    output = state.eval_run.params_path.parent
                    state.eval_report = json.loads((output / "report.json").read_text(encoding="utf-8"))
                    state.eval_metrics = json.loads((output / "metrics.json").read_text(encoding="utf-8"))
                except (OSError, ValueError) as error:
                    state.eval_status = ProcessStatus.FAILED
                    state.execution_message = f"Cannot load evaluation results: {error}"
        state.notice = state.execution_message
        self.refresh_input_state()
        self.update_ui_state()
        if state.close_requested:
            self.close()

    def on_inference_error(self, mode: str, error: QProcess.ProcessError) -> None:
        if error == QProcess.ProcessError.FailedToStart:
            if mode == "stop":
                self.on_inference_finished("stop", 1, QProcess.ExitStatus.CrashExit)
                return
            setattr(self.state, f"{mode}_status", ProcessStatus.FAILED)
            self.state.execution_message = (
                f"{mode.title()} 시작 실패: {getattr(self, f'{mode}_process').errorString()}"
            )
            self.update_ui_state()
            if self.state.close_requested:
                self.close()

    def on_inference_stop(self, mode: str) -> None:
        """Request child termination and keep inputs locked until finished."""
        if getattr(self.state, f"{mode}_status") != ProcessStatus.RUNNING:
            return
        setattr(self.state, f"{mode}_status", ProcessStatus.STOPPING)
        self.state.execution_message = f"{mode.title()} stopping"
        process = getattr(self, f"{mode}_process")
        if os.name == "nt":
            self.state.stop_pending = True
            self.inference_stop_process.start(
                "taskkill", ["/PID", str(process.processId()), "/T", "/F"]
            )
            self.inference_stop_timer.start()
        else:
            try:
                os.killpg(process.processId(), signal.SIGKILL)
            except ProcessLookupError:
                process.kill()
        self.update_ui_state()

    def update_ui_state(self) -> None:
        """Render controls and HUD exclusively from explicit UI state."""
        state = self.state
        busy = state.busy
        train_data = state.dataset_ready and {"train", "val"}.issubset(state.available_splits)
        eval_data = state.dataset_ready and state.eval_split in state.available_splits
        mode = state.weight_mode
        self.rescanDatasetButton.setEnabled(not busy and state.selected_dataset_path is not None)
        self.predictRunButton.setEnabled(state.can_predict)
        self.predictRunButton.setToolTip(
            state.predict_data_error or state.output_error or ("Select or enter an output root"
                                   if not state.output_root.strip() else
            "Select class YAML, a checkpoint and input images"
                                   if not state.can_predict else ""))
        self.predictStopButton.setEnabled(state.predict_status == ProcessStatus.RUNNING)
        self.predictDataPathEdit.setText(str(state.predict_data_path or ""))
        self.predictDataPathEdit.setToolTip(
            state.predict_data_error or
            f"{len(state.predict_class_names)} classes; no dataset folders required"
        )
        self.evalExportButton.setEnabled(not busy and bool(state.eval_report))
        self.predictExportButton.setEnabled(not busy and bool(state.predict_results))
        self.predictRemoveFilesButton.setEnabled(not busy and bool(state.predict_selected))
        self.predictClearFilesButton.setEnabled(not busy and bool(state.predict_files))
        self.predictPreviousButton.setEnabled(state.predict_index > 0)
        self.predictNextButton.setEnabled(0 <= state.predict_index < len(state.predict_files) - 1)
        self.predictFitButton.setEnabled(bool(state.predict_files))
        self.predictViewModeCombo.setEnabled(bool(state.predict_files))
        self.evalCurveTypeCombo.setEnabled(bool(state.eval_report))
        self.evalCurveClassCombo.setEnabled(bool(state.eval_report))
        self.evalNormalizeMatrixCheck.setEnabled(bool(state.eval_report))
        for edit in (self.trainOutputRootEdit, self.evalOutputRootEdit,
                     self.predictOutputRootEdit):
            edit.blockSignals(True)
            edit.setText(state.output_root)
            edit.blockSignals(False)
            edit.setToolTip(state.output_error or
                            "Shared root for logs and runs. Relative paths use the project root.")
        for task in ("train", "eval", "predict"):
            getattr(self.ui, f"{task}OutputHint").setText(
                f"{config.RUNS_FOLDER}/{task}/<run>\n{config.LOGS_FOLDER}/{task}/<run>"
            )
        for task in ("train", "eval", "predict"):
            path = getattr(state, f"{task}_model_path")
            getattr(self, f"{task}WeightsEdit").setText(path.name if path else "")
            getattr(self, f"{task}WeightsEdit").setToolTip(str(path) if path else "")
        self.trainRunButton.setEnabled(state.can_train)
        self.trainStopButton.setEnabled(state.train_status == ProcessStatus.RUNNING)
        self.evalRunButton.setEnabled(state.can_eval)
        self.evalStopButton.setEnabled(state.eval_status == ProcessStatus.RUNNING)
        self.trainRunButton.setToolTip(
            "학습/평가 진행 중" if busy else
            state.output_error or "Select or enter an output root"
            if state.output_error or not state.output_root.strip() else
            "train/val 데이터셋이 필요합니다" if not train_data else
            "자동 다운로드는 아직 지원하지 않습니다" if mode == 1 else
            "Select a checkpoint" if mode in (2, 3) and not state.train_weights_ready else ""
        )
        self.evalRunButton.setToolTip(
            "학습/평가 진행 중" if busy else
            state.output_error or "Select or enter an output root"
            if state.output_error or not state.output_root.strip() else
            "평가 데이터셋과 split을 선택하세요" if not eval_data else
            "평가할 가중치를 선택하세요" if not state.eval_weights_ready else ""
        )
        for widget in (self.datasetGroup, self.trainSettings, self.evalSettings,
                       self.ui.predictSettings):
            widget.setEnabled(not busy)
        self.evalSplitCombo.setEnabled(bool(state.available_splits & {"val", "test"}))
        splits = [split for split in ("val", "test") if split in state.available_splits]
        if [self.evalSplitCombo.itemText(i) for i in range(self.evalSplitCombo.count())] != splits:
            self.evalSplitCombo.blockSignals(True)
            self.evalSplitCombo.clear()
            self.evalSplitCombo.addItems(splits)
            self.evalSplitCombo.setCurrentIndex(self.evalSplitCombo.findText(state.eval_split))
            self.evalSplitCombo.blockSignals(False)
        self.datasetPathEdit.setText(str(state.selected_dataset_path or ""))
        self.datasetClassesLabel.setText(
            f"클래스 {len(state.class_names)}개 · {', '.join(state.class_names)}"
            if state.class_names else "클래스 —"
        )
        self.datasetSplitStatusLabel.setText("    ".join(
            f"{split.title()} {'✓' if split in state.available_splits else '—'}"
            for split in ("train", "val", "test")
        ))
        self.datasetAnnotationStatusLabel.setText(
            "Annotation 파일 확인 완료" if state.dataset_ready else state.dataset_error
        )
        self.datasetAnnotationStatusLabel.setToolTip(state.dataset_error)

        if state.dataset_ready:
            splits = "/".join(split for split in ("train", "val", "test")
                              if split in state.available_splits)
            dataset_text = f"Ready · {len(state.class_names)} classes"
            dataset_tip = f"{state.dataset_path}\nSplits: {splits}"
            dataset_tone = "ready"
        else:
            selected = state.selected_dataset_path is not None
            dataset_text = "Check dataset" if selected else "Not selected"
            dataset_tip = state.dataset_error or "Select a dataset"
            dataset_tone = "error" if selected else "warning"
        if mode == 0:
            train_text = "Checkpoint not used" if state.train_weights_ready else "From scratch"
            train_tone = "warning" if state.train_weights_ready else "neutral"
            train_tip = (f"{state.train_model_path}\nFrom scratch: selected checkpoint will not be used."
                         if state.train_weights_ready else "Train without a checkpoint")
        else:
            train_text = ("Not supported" if mode == 1 else
                          ("Fine-tune ready" if mode == 3 else "Resume ready")
                          if state.train_weights_ready else "Checkpoint required")
            train_tone = "ready" if mode in (2, 3) and state.train_weights_ready else "warning"
            train_tip = (f"{state.train_model_path}\n" + (
                "Load compatible model weights; start a new training run."
                if mode == 3 else "Restore the same model, epoch and optimizer state.")
                if mode in (2, 3) and state.train_weights_ready else train_text)
        process_status = getattr(state, f"{state.execution_task or 'train'}_status")
        tone = {
            ProcessStatus.IDLE: "neutral", ProcessStatus.STARTING: "active",
            ProcessStatus.RUNNING: "active", ProcessStatus.STOPPING: "warning",
            ProcessStatus.STOPPED: "warning", ProcessStatus.COMPLETED: "ready",
            ProcessStatus.FAILED: "error",
        }[process_status]
        statuses = [
            (self.hud_dataset, dataset_text, dataset_tone, dataset_tip),
            (self.hud_train_weights, train_text, train_tone, train_tip),
            (self.hud_eval_weights, "Checkpoint ready" if state.eval_weights_ready else "Not selected",
             "ready" if state.eval_weights_ready else "warning",
             str(state.eval_model_path) if state.eval_weights_ready else "Select an evaluation checkpoint"),
            (self.globalStatusLabel, state.execution_message, tone, state.execution_message),
        ]
        for label, text, tone, hint in statuses:
            label.setText(text)
            label.setToolTip(hint)
            if label.property("tone") != tone:
                label.setProperty("tone", tone)
                label.style().unpolish(label)
                label.style().polish(label)
                label.update()

        self.status_bar.showMessage(state.notice)
        if not hasattr(self, "rendered_eval"):
            return
        eval_active = state.eval_status in (ProcessStatus.STARTING, ProcessStatus.RUNNING,
                                           ProcessStatus.STOPPING)
        self.evalProgressBar.setRange(0, 0 if eval_active else 1)
        self.evalProgressBar.setValue(int(state.eval_status == ProcessStatus.COMPLETED))
        self.evalProgressBar.setFormat(state.execution_message if state.execution_task == "eval" else "Idle")
        key = (id(state.eval_report), id(state.eval_metrics), state.eval_curve, state.eval_class)
        if self.rendered_eval != key:
            self.rendered_eval = key
            rows = state.eval_report.get("classes", [])
            names = ["All classes", *(row["name"] for row in rows)]
            if [self.evalCurveClassCombo.itemText(i) for i in range(self.evalCurveClassCombo.count())] != names:
                self.evalCurveClassCombo.blockSignals(True)
                self.evalCurveClassCombo.clear()
                self.evalCurveClassCombo.addItems(names)
                self.evalCurveClassCombo.setCurrentIndex(state.eval_class)
                self.evalCurveClassCombo.blockSignals(False)
            self.evalPerformanceTable.setRowCount(len(rows))
            columns = ("name", "images", "instances", "precision", "recall", "f1", "ap50", "map")
            for row_index, row in enumerate(rows):
                for column, name in enumerate(columns):
                    value = row.get(name)
                    text = "—" if value is None else f"{value:.4f}" if isinstance(value, float) else str(value)
                    self.evalPerformanceTable.setItem(row_index, column, QTableWidgetItem(text))
            values = state.eval_metrics
            ap = values.get("coco_eval_bbox", [])
            p, r = values.get("precision"), values.get("recall")
            f1 = (2*p*r/(p+r) if p+r else 0.0) if p is not None and r is not None else None
            for label, value in ((self.evalMapCardValue, ap[0] if ap else None),
                                  (self.evalPrecisionCardValue, p), (self.evalRecallCardValue, r),
                                  (self.evalF1CardValue, f1)):
                label.setText("—" if value is None else f"{value:.4f}")
            chart, x_axis, y_axis, series, _ = self.eval_curve_chart
            curve_key = ("PR", "P", "R", "F1")[state.eval_curve]
            curve = state.eval_report.get("curves", {}).get(curve_key, {})
            category = state.eval_class - 1 if state.eval_class else len(rows)
            points = []
            if curve and category < len(curve["y"]):
                points = [QPointF(x, y) for x, y in zip(curve["x"], curve["y"][category]) if y is not None]
            series["curve"].replace(points)
            series["curve"].setPointsVisible(False)
            series["curve"].setName(names[state.eval_class] if state.eval_class < len(names) else "All classes")
            chart.setTitle(self.evalCurveTypeCombo.currentText())
            x_axis.setTitleText("Recall" if curve_key == "PR" else "Confidence")
            x_axis.setLabelFormat("%.1f")
            x_axis.setRange(0, 1)
            y_axis.setRange(0, 1)
        matrix_path = (state.eval_run.params_path.parent /
                       ("confusion_matrix_normalized.png" if state.eval_normalized else "confusion_matrix.png")
                       if state.eval_run and state.eval_report else None)
        if matrix_path != self.matrix_image_path:
            self.matrix_image_path = matrix_path
            self.matrix_pixmap = QPixmap(str(matrix_path)) if matrix_path else QPixmap()
        if not self.matrix_pixmap.isNull():
            self.eval_matrix_view.setPixmap(self.matrix_pixmap.scaled(
                self.eval_matrix_view.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        else:
            self.eval_matrix_view.setText("Awaiting evaluation")

        files = state.predict_files
        listed = [self.predictFilesList.item(i).toolTip() for i in range(self.predictFilesList.count())]
        if listed != [str(path) for path in files]:
            self.predictFilesList.blockSignals(True)
            self.predictFilesList.clear()
            for path in files:
                self.predictFilesList.addItem(path.name)
                self.predictFilesList.item(self.predictFilesList.count() - 1).setToolTip(str(path))
            self.predictFilesList.setCurrentRow(state.predict_index)
            self.predictFilesList.blockSignals(False)
        self.predictFileCountLabel.setText(f"{len(files)} images")
        self.predictPositionLabel.setText(f"{state.predict_index + 1} / {len(files)}")
        source = files[state.predict_index] if 0 <= state.predict_index < len(files) else None
        record = state.predict_results.get(str(source), {})
        image_path = (Path(record["overlay"]) if state.predict_view_mode == 0 and record.get("overlay") else source)
        if image_path != self.preview_image_path:
            self.preview_image_path = image_path
            reader = QImageReader(str(image_path)) if image_path else None
            if reader:
                reader.setAutoTransform(True)
            self.preview_pixmap = QPixmap.fromImage(reader.read()) if reader else QPixmap()
        self.predictCurrentFileLabel.setText(source.name if source else "Select images")
        self.predictCurrentFileLabel.setToolTip(str(source) if source else "")
        if not self.preview_pixmap.isNull():
            self.predictImageViewer.setPixmap(self.preview_pixmap.scaled(
                self.predictImageViewer.size(), Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
        else:
            self.predictImageViewer.setText("Cannot read image" if source else "Select images to preview")
        results = state.predict_results
        self.predictProcessedCardValue.setText(f"{len(results)} / {len(files)}")
        total = sum(len(item.get("labels", [])) for item in results.values())
        classes = {label for item in results.values() for label in item.get("labels", [])}
        elapsed = [item["elapsed_ms"] for item in results.values() if "elapsed_ms" in item]
        self.predictTotalCardValue.setText(str(total))
        self.predictClassesCardValue.setText(str(len(classes)))
        self.predictLatencyCardValue.setText(f"{sum(elapsed)/len(elapsed):.1f} ms" if elapsed else "—")
        self.predictProgressBar.setRange(0, max(1, len(files)))
        self.predictProgressBar.setValue(len(results))
        self.predictProgressBar.setFormat(state.execution_message if state.execution_task == "predict" else "Idle")
        key = (id(results), len(results), state.predict_index)
        if self.rendered_predictions != key:
            self.rendered_predictions = key
            labels, scores, boxes = record.get("labels", []), record.get("scores", []), record.get("boxes", [])
            self.predictDetectionsTable.setRowCount(len(labels))
            names = state.predict_names
            for row, (label, score, box) in enumerate(zip(labels, scores, boxes)):
                name = names[label] if 0 <= label < len(names) else str(label)
                for column, value in enumerate((label, name, f"{score:.4f}", *(f"{v:.1f}" for v in box))):
                    self.predictDetectionsTable.setItem(row, column, QTableWidgetItem(str(value)))
            self.predictCoordinatesLabel.setText(record.get("error", "Coordinates: original image pixels"))
            self.predictClassTotalsTable.setRowCount(len(classes))
            for row, label in enumerate(sorted(classes)):
                matched = [(item, index) for item in results.values()
                           for index, value in enumerate(item.get("labels", [])) if value == label]
                name = names[label] if 0 <= label < len(names) else str(label)
                values = (label, name, len(matched), len({item["source"] for item, _ in matched}))
                for column, value in enumerate(values):
                    self.predictClassTotalsTable.setItem(row, column, QTableWidgetItem(str(value)))

    def on_eval_browse_weights_btn(self, *, mode: str = "eval") -> None:
        """Select evaluation weights and recalculate execution availability."""
        filename, _ = QFileDialog.getOpenFileName(
            self, f"Select {mode} checkpoint", str(self.last_browse_folder),
            "Model Files (*.pt *.pth);;All Files (*)",
        )
        if not filename:
            return
        selected = Path(filename)
        valid = selected.is_file()
        setattr(self.state, f"{mode}_model_path", selected if valid else None)
        setattr(self.state, f"{mode}_weights_ready", valid)
        if valid:
            self.last_browse_folder = selected.parent
        else:
            self.state.notice = f"가중치 파일 없음: {selected}"
        self.update_ui_state()
