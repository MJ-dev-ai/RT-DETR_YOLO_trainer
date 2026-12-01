from datetime import datetime
import json
import os
import sys

from logging import Logger
from pathlib import Path
import yaml
from PySide6.QtCore import QProcess, QProcessEnvironment, QTimer, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QGroupBox,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QStatusBar,
    QTabWidget,
    QTableWidget,
    QWidget,
    QFileDialog,
)

from app.training_dashboard import TrainingDashboard
from app.console_output import ConsoleOutput
from app.ui_main_window import Ui_MainWindow
from config import config


class MainWindow(QMainWindow):
    """Load the Designer UI and expose widgets; execution is connected separately."""

    def __init__(self, logger: Logger) -> None:
        super().__init__()
        self.logger = logger
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.connect_ui()
        self.initialize()
        self.training_dashboard = TrainingDashboard(self)

        self.fullscreen_shortcut = QShortcut(QKeySequence("F11"), self)
        self.fullscreen_shortcut.activated.connect(self.toggle_fullscreen)
        self.exit_fullscreen_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        self.exit_fullscreen_shortcut.activated.connect(self.exit_fullscreen)

    def connect_ui(self) -> None:
        self.central_widget: QWidget = self.ui.centralWidget
        self.appTitle: QLabel = self.ui.appTitle
        self.subtitleLabel: QLabel = self.ui.subtitleLabel
        self.globalStatusLabel: QLabel = self.ui.globalStatusLabel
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
        self.trainRunsEdit: QLineEdit = self.ui.trainRunsEdit
        self.trainLogsEdit: QLineEdit = self.ui.trainLogsEdit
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
        self.evalRunsEdit: QLineEdit = self.ui.evalRunsEdit
        self.evalLogsEdit: QLineEdit = self.ui.evalLogsEdit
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
        self.trainRunButton.clicked.connect(self.on_train_run)
        self.trainStopButton.clicked.connect(self.on_train_stop)
        self.evalBrowseWeightsButton.clicked.connect(self.on_eval_browse_weights_btn)
        self.trainWeightModeCombo.currentIndexChanged.connect(self.update_run_buttons)
        self.evalSplitCombo.currentTextChanged.connect(self.update_run_buttons)

    def initialize(self) -> None:
        self.last_browse_folder = Path(__file__).resolve().parent
        self.train_model_path: Path | None = None
        self.eval_model_path: Path | None = None
        self.dataset_path: Path | None = None
        self.dataset_loaded = False
        self.annotation_paths: dict[str, Path] = {}
        self.class_names: list[str] = []
        self.datasetPathEdit.setReadOnly(True)
        self.trainWeightsEdit.setReadOnly(True)
        self.evalWeightsEdit.setReadOnly(True)
        self.train_process = QProcess(self)
        self.train_process.started.connect(self.on_train_started)
        self.train_process.readyReadStandardOutput.connect(self.read_train_console)
        self.train_console_output: ConsoleOutput | None = None
        self.train_process.finished.connect(self.on_train_finished)
        self.train_process.errorOccurred.connect(self.on_train_error)
        self.train_timer = QTimer(self)
        self.train_timer.setInterval(20_000)
        self.train_timer.timeout.connect(self.update_train_dashboard)
        self.stop_process = QProcess(self)
        self.stop_process.finished.connect(self.on_stop_finished)
        self.stop_process.errorOccurred.connect(lambda _: self.train_process.kill())
        self.train_console_path: Path | None = None
        self.train_metrics_path: Path | None = None
        self.train_stop_requested = False
        self.close_after_training = False
        self.trainStopButton.setText("■ Stop")
        self.eval_process = QProcess(self)
        for process in (self.train_process, self.eval_process, self.stop_process):
            process.stateChanged.connect(self.update_run_buttons)
        self.update_run_buttons()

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
        """Select a checkpoint path; this does not load a model."""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select RT-DETRv4 Model file", str(self.last_browse_folder),
            "Model Files (*.pt *.pth);;All Files (*)",
        )
        if not filename:
            return
        selected = Path(filename)
        self.train_model_path = None
        self.trainWeightsEdit.clear()
        self.trainWeightsEdit.setToolTip("")
        if not selected.is_file():
            self.status_bar.showMessage(f"가중치 파일 없음: {selected}")
            self.logger.warning("Checkpoint file not found: %s", selected)
            self.update_run_buttons()
            return
        self.train_model_path = selected
        self.trainWeightsEdit.setText(selected.name)
        self.trainWeightsEdit.setToolTip(str(selected))
        self.last_browse_folder = selected.parent
        self.status_bar.showMessage(f"가중치 파일 선택: {selected.name}")
        self.update_run_buttons()

    def on_browse_dataset_btn(self) -> None:
        """Validate dataset paths and names; clear stale state on a new selection."""
        folder = QFileDialog.getExistingDirectory(
            self, "Select dataset folder", str(self.last_browse_folder)
        )
        if not folder:
            return
        selected = Path(folder)
        self.last_browse_folder = selected
        self.dataset_loaded = False
        self.dataset_path = None
        self.annotation_paths = {}
        self.class_names = []
        self.datasetPathEdit.setText(str(selected))
        self.datasetSplitStatusLabel.setText("Train —    Val —    Test —")
        self.datasetClassesLabel.setText("클래스 —")
        self.datasetAnnotationStatusLabel.setText("데이터셋 확인 중")
        self.datasetAnnotationStatusLabel.setToolTip("")
        self.evalSplitCombo.clear()
        self.evalSplitCombo.setEnabled(False)

        try:
            images, labels = selected / "images", selected / "labels"
            missing_dirs = [p.name for p in (images, labels) if not p.is_dir()]
            if missing_dirs:
                raise ValueError(f"필수 폴더 없음: {', '.join(missing_dirs)}")
            splits = []
            for split in ("train", "val", "test"):
                image_dir, label_dir = images / split, labels / split
                if (image_dir.is_dir() and label_dir.is_dir()
                        and any(p.is_file() for p in image_dir.iterdir())
                        and any(p.is_file() for p in label_dir.iterdir())):
                    splits.append(split)
            if not splits:
                raise ValueError("images와 labels에 파일이 있는 공통 split이 없습니다")

            yml = next((selected / name for name in ("data.yaml", "data.yml")
                        if (selected / name).is_file()), None)
            if yml is None:
                raise ValueError("data.yaml 또는 data.yml 파일이 없습니다")
            with yml.open(encoding="utf-8-sig") as file:
                data = yaml.safe_load(file)
            if not isinstance(data, dict):
                raise ValueError("데이터셋 YAML은 비어 있지 않은 매핑이어야 합니다")
            names = data.get("names")
            if isinstance(names, dict):
                if any(type(key) is not int for key in names):
                    raise ValueError("names의 클래스 ID는 정수여야 합니다")
                if sorted(names) != list(range(len(names))):
                    raise ValueError("names의 클래스 ID는 0부터 연속되어야 합니다")
                names = [names[key] for key in sorted(names)]
            if (not isinstance(names, list) or not names
                    or any(not isinstance(name, str) or not name.strip()
                           for name in names)):
                raise ValueError("names에 클래스 이름 목록 또는 ID별 이름을 지정하세요")

            annotation_paths = {
                split: selected / "annotations" / f"instances_{split}.json"
                for split in splits
            }
            missing = [p.name for p in annotation_paths.values() if not p.is_file()]
            if missing:
                raise ValueError(f"Annotation 없음: {', '.join(missing)}")
        except (OSError, ValueError, yaml.YAMLError) as error:
            message = f"데이터셋 선택 실패: {error}"
            self.datasetAnnotationStatusLabel.setText(message)
            self.datasetAnnotationStatusLabel.setToolTip(message)
            self.status_bar.showMessage(message)
            self.logger.warning("Dataset selection failed (%s): %s", selected, error)
            self.update_run_buttons()
            return

        self.dataset_path = selected
        self.annotation_paths = annotation_paths
        self.class_names = names
        self.dataset_loaded = True
        self.datasetClassesLabel.setText(
            f"클래스 {len(names)}개 · {', '.join(names)}"
        )
        self.datasetSplitStatusLabel.setText("    ".join(
            f"{split.title()} {'✓' if split in splits else '—'}"
            for split in ("train", "val", "test")
        ))
        self.datasetAnnotationStatusLabel.setText("Annotation 파일 확인 완료")
        eval_splits = [split for split in ("val", "test") if split in splits]
        self.evalSplitCombo.addItems(eval_splits)
        self.evalSplitCombo.setEnabled(bool(eval_splits))
        self.status_bar.showMessage("데이터셋 경로 확인 완료")
        self.update_run_buttons()

    def on_train_run(self) -> None:
        """Freeze UI options into per-run YAML files and start the training child."""
        self.update_run_buttons()
        if not self.trainRunButton.isEnabled():
            return
        try:
            if not self.dataset_loaded or self.dataset_path is None:
                raise ValueError("유효한 데이터셋을 먼저 선택하세요")
            if not {"train", "val"}.issubset(self.annotation_paths):
                raise ValueError("학습에는 train과 val split이 모두 필요합니다")
            with config.PARAMS_YAML_PATH.open(encoding="utf-8") as file:
                params = yaml.safe_load(file)
            with config.DATASET_YAML_PATH.open(encoding="utf-8") as file:
                dataset = yaml.safe_load(file)
            if not isinstance(params, dict) or not isinstance(dataset, dict):
                raise ValueError("기본 params/dataset YAML 형식이 잘못되었습니다")
            params["model"] = {"backbone": self.trainBackboneCombo.currentText(),
                               "teacher": self.trainTeacherCombo.currentText()}
            mode = self.trainWeightModeCombo.currentIndex()
            if mode == 1:
                raise ValueError("기본 가중치 자동 다운로드는 아직 연결되지 않았습니다")
            params["weights"].update(download=False, resume=mode == 2)
            if mode == 2:
                if self.train_model_path is None or not self.train_model_path.is_file():
                    raise ValueError("재개할 체크포인트 파일을 선택하세요")
                # Keep the teacher weights root; an absolute filename overrides it.
                params["weights"]["filename"] = str(self.train_model_path.resolve())
            params["runtime"].update(device=self.trainDeviceCombo.currentText(),
                                     seed=self.trainSeedSpin.value())
            train = params["train"]
            train.update(epoches=self.trainEpochsSpin.value(),
                         imgsz=self.trainImageSizeSpin.value(),
                         use_amp=self.trainAmpCheck.isChecked(),
                         use_ema=self.trainEmaCheck.isChecked())
            train["loader"].update(total_batch_size=self.trainBatchSpin.value(),
                                   num_workers=self.trainWorkersSpin.value())
            train["optimizer"].update(type=self.trainOptimizerCombo.currentText(),
                                     lr=self.trainLrSpin.value(),
                                     backbone_lr=self.trainBackboneLrSpin.value(),
                                     weight_decay=self.trainWeightDecaySpin.value())
            train["scheduler"].update(name=self.trainSchedulerCombo.currentText(),
                                     warmup_iter=self.trainWarmupSpin.value())
            dataset.update(root=str(self.dataset_path.resolve()),
                           names=dict(enumerate(self.class_names)),
                           num_classes=len(self.class_names))
            for split in ("train", "val", "test"):
                dataset[split] = ({"img_folder": f"images/{split}",
                                   "ann_file": str(self.annotation_paths[split].resolve())}
                                  if split in self.annotation_paths else None)
            augmentation = dataset["augmentation"]
            augmentation["enabled"] = self.trainAugmentationCheck.isChecked()
            # Short UI runs must not retain augmentation epochs beyond their length.
            epochs = train["epoches"]
            if "flat_epoch" in train["scheduler"]:
                train["scheduler"]["flat_epoch"] = min(
                    train["scheduler"]["flat_epoch"], epochs - 1
                )
            schedule = augmentation.get("schedule", {})
            if "epoch" in schedule:
                schedule["epoch"] = [min(value, epochs) for value in schedule["epoch"]]
            mixup = augmentation.get("mixup", {})
            if "mixup_epochs" in mixup:
                mixup["mixup_epochs"] = [min(value, epochs) for value in mixup["mixup_epochs"]]
            run_name = (self.trainRunNameEdit.text().strip()
                        or datetime.now().strftime("run_%Y%m%d_%H%M%S_%f"))
            if (Path(run_name).name != run_name or run_name in (".", "..")
                    or any(c in run_name for c in '<>:"/\\|?*')):
                raise ValueError("Run 이름은 경로 구분자 없는 폴더명이어야 합니다")
            runs = self.trainRunsEdit.text().strip()
            logs = self.trainLogsEdit.text().strip()
            if not runs or not logs:
                raise ValueError("Run과 log 저장 경로를 입력하세요")
            run_dir = (config.ROOT_PATH / runs / run_name).resolve()
            log_dir = (config.ROOT_PATH / logs / run_name).resolve()
            params["output"].update(run_name=run_name,
                                    runs=str(run_dir.parent), logs=str(log_dir.parent))
            console_path = run_dir / "train_console.log"
            metrics_path = log_dir / "metrics.jsonl"
            params["logging"].update(console_file=str(console_path),
                                     metrics_file=str(metrics_path))
            run_dir.mkdir(parents=True, exist_ok=False)
            log_dir.mkdir(parents=True, exist_ok=True)
            params_path, dataset_path = run_dir / "params.yml", run_dir / "dataset.yml"
            for path, values in ((params_path, params), (dataset_path, dataset)):
                path.write_text(yaml.safe_dump(values, allow_unicode=True,
                                                sort_keys=False), encoding="utf-8")
        except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
            message = f"학습 시작 실패: {error}"
            self.status_bar.showMessage(message)
            self.trainConsoleEdit.appendPlainText(message)
            self.logger.exception("Failed to prepare training")
            return

        self.train_console_path = console_path
        self.train_metrics_path = metrics_path
        self.train_total_epochs = epochs
        self.train_stop_requested = False
        self.training_dashboard.reset()
        self.trainConsoleEdit.clear()
        self.trainConsoleEdit.setMaximumBlockCount(5000)
        self.trainConsoleEdit.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.train_console_output = ConsoleOutput(self.trainConsoleEdit, console_path)
        self.trainConfigPreview.setPlainText(
            params_path.read_text(encoding="utf-8") + "\n---\n"
            + dataset_path.read_text(encoding="utf-8"))
        self.trainProgressBar.setRange(0, epochs)
        self.trainProgressBar.setValue(0)
        self.trainProgressBar.setFormat("학습 시작 중")
        for card in (self.trainEpochCardValue, self.trainLossCardValue,
                     self.trainMapCardValue, self.trainEtaCardValue):
            card.setText("—")
        self.trainRunButton.setEnabled(False)
        self.trainStopButton.setEnabled(False)
        self.train_process.setWorkingDirectory(str(config.ROOT_PATH))
        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONIOENCODING", "utf-8")
        env.insert("PYTHONUNBUFFERED", "1")
        env.insert("RTDETR_PROGRESS", "1")
        self.train_process.setProcessEnvironment(env)
        self.train_process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.train_process.start(sys.executable, [
            "-u", "-m", "app.train_process", "--params", str(params_path),
            "--dataset", str(dataset_path),
        ])

    def on_train_started(self) -> None:
        if self.train_stop_requested:
            self.on_train_stop()
            return
        self.train_timer.start()
        self.trainStopButton.setEnabled(True)
        self.trainProgressBar.setFormat("학습 중 · %v / %m epochs")
        self.globalStatusLabel.setText("●  학습 중")

    def read_train_console(self, *, final: bool = False) -> None:
        """Display merged stdout/stderr immediately, independent of the metrics timer."""
        data = bytes(self.train_process.readAllStandardOutput())
        if self.train_console_output is None:
            return
        try:
            self.train_console_output.feed(data, final=final)
        except OSError as error:
            self.status_bar.showMessage(f"콘솔 파일 저장 실패: {error}")
            self.logger.error("Failed to save console output: %s", error)

    def update_train_dashboard(self) -> None:
        """Poll completed epoch metrics; live console output is handled separately."""
        try:
            if self.train_metrics_path and self.train_metrics_path.is_file():
                with self.train_metrics_path.open(encoding="utf-8") as file:
                    lines = file.readlines()
                by_epoch = {}
                for line in lines:
                    if not line.endswith("\n"):
                        continue
                    try:
                        stats = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if (isinstance(stats, dict) and type(stats.get("epoch")) is int
                            and stats["epoch"] >= 0):
                        by_epoch[stats["epoch"]] = stats
                records = [by_epoch[epoch] for epoch in sorted(by_epoch)]
                self.training_dashboard.render(records, self.train_total_epochs)
        except (OSError, ValueError, TypeError) as error:
            self.status_bar.showMessage(f"로그 읽기 실패: {error}")
            self.logger.warning("Failed to read training logs: %s", error)

    def on_train_finished(self, exit_code: int, exit_status) -> None:
        self.train_timer.stop()
        self.read_train_console(final=True)
        self.update_train_dashboard()
        if self.train_stop_requested:
            status = "학습 중지"
        elif exit_code == 0 and exit_status == QProcess.ExitStatus.NormalExit:
            status = "학습 완료"
        else:
            status = f"학습 실패 (종료 코드 {exit_code}) · 콘솔 로그 확인"
        self.trainProgressBar.setFormat(status)
        self.globalStatusLabel.setText(status)
        self.status_bar.showMessage(status)
        self.update_run_buttons()
        self.trainStopButton.setEnabled(False)
        if self.close_after_training:
            self.close()

    def on_train_error(self, error) -> None:
        if self.train_stop_requested and error == QProcess.ProcessError.Crashed:
            # A forced user stop is reported by finished as stopped, not failed.
            return
        self.train_timer.stop()
        self.update_train_dashboard()
        message = f"학습 프로세스 오류: {self.train_process.errorString()}"
        self.status_bar.showMessage(message)
        self.trainConsoleEdit.appendPlainText(message)
        self.globalStatusLabel.setText(message)
        self.logger.error(message)
        if error == QProcess.ProcessError.FailedToStart:
            self.update_run_buttons()
            self.trainStopButton.setEnabled(False)
            self.trainProgressBar.setFormat("학습 시작 실패")
            if self.close_after_training:
                self.close()

    def on_train_stop(self) -> None:
        """Stop training and DataLoader children; retain existing saved files."""
        if self.train_process.state() == QProcess.ProcessState.NotRunning:
            return
        self.train_stop_requested = True
        self.train_timer.stop()
        self.trainStopButton.setEnabled(False)
        self.status_bar.showMessage("학습 중지 중")
        self.globalStatusLabel.setText("학습 중지 중")
        self.trainProgressBar.setFormat("학습 중지 중")
        self.logger.info("Training stop requested")
        if self.train_process.state() == QProcess.ProcessState.Starting:
            return
        if os.name == "nt":
            # Stop DataLoader children as well as the training process.
            self.stop_process.start("taskkill", ["/PID", str(self.train_process.processId()),
                                                 "/T", "/F"])
        else:
            self.train_process.kill()

    def on_stop_finished(self, exit_code: int, exit_status) -> None:
        if exit_code and self.train_process.state() != QProcess.ProcessState.NotRunning:
            self.train_process.kill()

    def closeEvent(self, event) -> None:
        if self.train_process.state() != QProcess.ProcessState.NotRunning:
            event.ignore()
            self.close_after_training = True
            if not self.train_stop_requested:
                self.on_train_stop()
            return
        self.train_timer.stop()
        super().closeEvent(event)

    def update_run_buttons(self, *_args) -> None:
        """Allow train/eval only when idle and required input files are available."""
        busy = any(process.state() != QProcess.ProcessState.NotRunning
                   for process in (self.train_process, self.eval_process, self.stop_process))
        dataset_ready = (self.dataset_loaded and self.dataset_path is not None
                         and self.dataset_path.is_dir())
        train_data = dataset_ready and all(
            split in self.annotation_paths and self.annotation_paths[split].is_file()
            and (self.dataset_path / "images" / split).is_dir()
            for split in ("train", "val")
        )
        mode = self.trainWeightModeCombo.currentIndex()
        train_weights = mode == 0 or (mode == 2 and self.train_model_path is not None
                                      and self.train_model_path.is_file())
        split = self.evalSplitCombo.currentText()
        eval_data = (dataset_ready and split in self.annotation_paths
                     and self.annotation_paths[split].is_file()
                     and (self.dataset_path / "images" / split).is_dir())
        eval_weights = self.eval_model_path is not None and self.eval_model_path.is_file()
        self.trainStopButton.setEnabled(
            self.train_process.state() == QProcess.ProcessState.Running
            and not self.train_stop_requested
        )
        self.trainRunButton.setEnabled(bool(not busy and train_data and train_weights))
        self.evalRunButton.setEnabled(bool(not busy and eval_data and eval_weights))
        self.trainRunButton.setToolTip(
            "학습/평가 진행 중" if busy else
            "train/val 데이터셋이 필요합니다" if not train_data else
            "자동 다운로드는 아직 지원하지 않습니다" if mode == 1 else
            "재개할 가중치를 선택하세요" if not train_weights else ""
        )
        self.evalRunButton.setToolTip(
            "학습/평가 진행 중" if busy else
            "평가 데이터셋과 split을 선택하세요" if not eval_data else
            "평가할 가중치를 선택하세요" if not eval_weights else ""
        )
        # Keep configuration stable while a process owns the selected inputs.
        for widget in (self.datasetGroup, self.trainSettings, self.evalSettings):
            widget.setEnabled(not busy)

    def on_eval_browse_weights_btn(self) -> None:
        """Select evaluation weights and recalculate execution availability."""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select evaluation checkpoint", str(self.last_browse_folder),
            "Model Files (*.pt *.pth);;All Files (*)",
        )
        if not filename:
            return
        selected = Path(filename)
        self.eval_model_path = selected if selected.is_file() else None
        self.evalWeightsEdit.setText(selected.name if self.eval_model_path else "")
        self.evalWeightsEdit.setToolTip(str(selected) if self.eval_model_path else "")
        if self.eval_model_path:
            self.last_browse_folder = selected.parent
        else:
            self.status_bar.showMessage(f"가중치 파일 없음: {selected}")
        self.update_run_buttons()
