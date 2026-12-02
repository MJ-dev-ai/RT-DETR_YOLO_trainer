# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QComboBox,
    QDoubleSpinBox, QFormLayout, QFrame, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMainWindow, QPlainTextEdit,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy,
    QSpacerItem, QSpinBox, QSplitter, QStatusBar,
    QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1480, 960)
        MainWindow.setMinimumSize(QSize(1120, 760))
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.mainLayout = QVBoxLayout(self.centralWidget)
        self.mainLayout.setSpacing(8)
        self.mainLayout.setObjectName(u"mainLayout")
        self.statusHud = QFrame(self.centralWidget)
        self.statusHud.setObjectName(u"statusHud")
        self.statusHud.setMinimumSize(QSize(0, 92))
        self.headerLayout = QHBoxLayout(self.statusHud)
        self.headerLayout.setSpacing(12)
        self.headerLayout.setObjectName(u"headerLayout")
        self.headerLayout.setContentsMargins(12, 12, 12, 12)
        self.brandLayout = QVBoxLayout()
        self.brandLayout.setSpacing(4)
        self.brandLayout.setObjectName(u"brandLayout")
        self.appTitle = QLabel(self.statusHud)
        self.appTitle.setObjectName(u"appTitle")

        self.brandLayout.addWidget(self.appTitle)

        self.subtitleLabel = QLabel(self.statusHud)
        self.subtitleLabel.setObjectName(u"subtitleLabel")

        self.brandLayout.addWidget(self.subtitleLabel)


        self.headerLayout.addLayout(self.brandLayout)

        self.hudDatasetCard = QFrame(self.statusHud)
        self.hudDatasetCard.setObjectName(u"hudDatasetCard")
        self.hudDatasetLayout = QVBoxLayout(self.hudDatasetCard)
        self.hudDatasetLayout.setSpacing(4)
        self.hudDatasetLayout.setObjectName(u"hudDatasetLayout")
        self.hudDatasetLayout.setContentsMargins(10, 10, 10, 10)
        self.hudDatasetTitle = QLabel(self.hudDatasetCard)
        self.hudDatasetTitle.setObjectName(u"hudDatasetTitle")

        self.hudDatasetLayout.addWidget(self.hudDatasetTitle)

        self.hudDatasetValue = QLabel(self.hudDatasetCard)
        self.hudDatasetValue.setObjectName(u"hudDatasetValue")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.hudDatasetValue.sizePolicy().hasHeightForWidth())
        self.hudDatasetValue.setSizePolicy(sizePolicy)

        self.hudDatasetLayout.addWidget(self.hudDatasetValue)


        self.headerLayout.addWidget(self.hudDatasetCard)

        self.hudTrainWeightsCard = QFrame(self.statusHud)
        self.hudTrainWeightsCard.setObjectName(u"hudTrainWeightsCard")
        self.hudTrainWeightsLayout = QVBoxLayout(self.hudTrainWeightsCard)
        self.hudTrainWeightsLayout.setSpacing(4)
        self.hudTrainWeightsLayout.setObjectName(u"hudTrainWeightsLayout")
        self.hudTrainWeightsLayout.setContentsMargins(10, 10, 10, 10)
        self.hudTrainWeightsTitle = QLabel(self.hudTrainWeightsCard)
        self.hudTrainWeightsTitle.setObjectName(u"hudTrainWeightsTitle")

        self.hudTrainWeightsLayout.addWidget(self.hudTrainWeightsTitle)

        self.hudTrainWeightsValue = QLabel(self.hudTrainWeightsCard)
        self.hudTrainWeightsValue.setObjectName(u"hudTrainWeightsValue")
        sizePolicy.setHeightForWidth(self.hudTrainWeightsValue.sizePolicy().hasHeightForWidth())
        self.hudTrainWeightsValue.setSizePolicy(sizePolicy)

        self.hudTrainWeightsLayout.addWidget(self.hudTrainWeightsValue)


        self.headerLayout.addWidget(self.hudTrainWeightsCard)

        self.hudEvalWeightsCard = QFrame(self.statusHud)
        self.hudEvalWeightsCard.setObjectName(u"hudEvalWeightsCard")
        self.hudEvalWeightsLayout = QVBoxLayout(self.hudEvalWeightsCard)
        self.hudEvalWeightsLayout.setSpacing(4)
        self.hudEvalWeightsLayout.setObjectName(u"hudEvalWeightsLayout")
        self.hudEvalWeightsLayout.setContentsMargins(10, 10, 10, 10)
        self.hudEvalWeightsTitle = QLabel(self.hudEvalWeightsCard)
        self.hudEvalWeightsTitle.setObjectName(u"hudEvalWeightsTitle")

        self.hudEvalWeightsLayout.addWidget(self.hudEvalWeightsTitle)

        self.hudEvalWeightsValue = QLabel(self.hudEvalWeightsCard)
        self.hudEvalWeightsValue.setObjectName(u"hudEvalWeightsValue")
        sizePolicy.setHeightForWidth(self.hudEvalWeightsValue.sizePolicy().hasHeightForWidth())
        self.hudEvalWeightsValue.setSizePolicy(sizePolicy)

        self.hudEvalWeightsLayout.addWidget(self.hudEvalWeightsValue)


        self.headerLayout.addWidget(self.hudEvalWeightsCard)

        self.hudExecutionCard = QFrame(self.statusHud)
        self.hudExecutionCard.setObjectName(u"hudExecutionCard")
        self.hudExecutionLayout = QVBoxLayout(self.hudExecutionCard)
        self.hudExecutionLayout.setSpacing(4)
        self.hudExecutionLayout.setObjectName(u"hudExecutionLayout")
        self.hudExecutionLayout.setContentsMargins(10, 10, 10, 10)
        self.hudExecutionTitle = QLabel(self.hudExecutionCard)
        self.hudExecutionTitle.setObjectName(u"hudExecutionTitle")

        self.hudExecutionLayout.addWidget(self.hudExecutionTitle)

        self.globalStatusLabel = QLabel(self.hudExecutionCard)
        self.globalStatusLabel.setObjectName(u"globalStatusLabel")
        sizePolicy.setHeightForWidth(self.globalStatusLabel.sizePolicy().hasHeightForWidth())
        self.globalStatusLabel.setSizePolicy(sizePolicy)

        self.hudExecutionLayout.addWidget(self.globalStatusLabel)


        self.headerLayout.addWidget(self.hudExecutionCard)

        self.headerLayout.setStretch(0, 1)
        self.headerLayout.setStretch(1, 1)
        self.headerLayout.setStretch(2, 1)
        self.headerLayout.setStretch(3, 1)
        self.headerLayout.setStretch(4, 1)

        self.mainLayout.addWidget(self.statusHud)

        self.datasetGroup = QGroupBox(self.centralWidget)
        self.datasetGroup.setObjectName(u"datasetGroup")
        self.datasetGroupLayout = QVBoxLayout(self.datasetGroup)
        self.datasetGroupLayout.setSpacing(4)
        self.datasetGroupLayout.setObjectName(u"datasetGroupLayout")
        self.datasetPathLayout = QHBoxLayout()
        self.datasetPathLayout.setSpacing(4)
        self.datasetPathLayout.setObjectName(u"datasetPathLayout")
        self.datasetPathEdit = QLineEdit(self.datasetGroup)
        self.datasetPathEdit.setObjectName(u"datasetPathEdit")

        self.datasetPathLayout.addWidget(self.datasetPathEdit)

        self.browseDatasetButton = QPushButton(self.datasetGroup)
        self.browseDatasetButton.setObjectName(u"browseDatasetButton")
        self.browseDatasetButton.setMinimumSize(QSize(0, 36))

        self.datasetPathLayout.addWidget(self.browseDatasetButton)

        self.rescanDatasetButton = QPushButton(self.datasetGroup)
        self.rescanDatasetButton.setObjectName(u"rescanDatasetButton")
        self.rescanDatasetButton.setMinimumSize(QSize(0, 36))

        self.datasetPathLayout.addWidget(self.rescanDatasetButton)


        self.datasetGroupLayout.addLayout(self.datasetPathLayout)

        self.datasetSummaryLayout = QHBoxLayout()
        self.datasetSummaryLayout.setSpacing(4)
        self.datasetSummaryLayout.setObjectName(u"datasetSummaryLayout")
        self.datasetSplitStatusLabel = QLabel(self.datasetGroup)
        self.datasetSplitStatusLabel.setObjectName(u"datasetSplitStatusLabel")

        self.datasetSummaryLayout.addWidget(self.datasetSplitStatusLabel)

        self.datasetClassesLabel = QLabel(self.datasetGroup)
        self.datasetClassesLabel.setObjectName(u"datasetClassesLabel")

        self.datasetSummaryLayout.addWidget(self.datasetClassesLabel)

        self.datasetAnnotationStatusLabel = QLabel(self.datasetGroup)
        self.datasetAnnotationStatusLabel.setObjectName(u"datasetAnnotationStatusLabel")

        self.datasetSummaryLayout.addWidget(self.datasetAnnotationStatusLabel)


        self.datasetGroupLayout.addLayout(self.datasetSummaryLayout)


        self.mainLayout.addWidget(self.datasetGroup)

        self.workflowTabs = QTabWidget(self.centralWidget)
        self.workflowTabs.setObjectName(u"workflowTabs")
        self.trainTab = QWidget()
        self.trainTab.setObjectName(u"trainTab")
        self.trainTabLayout = QVBoxLayout(self.trainTab)
        self.trainTabLayout.setSpacing(12)
        self.trainTabLayout.setObjectName(u"trainTabLayout")
        self.trainSplitter = QSplitter(self.trainTab)
        self.trainSplitter.setObjectName(u"trainSplitter")
        self.trainSplitter.setOrientation(Qt.Orientation.Horizontal)
        self.trainSettingsScroll = QScrollArea(self.trainSplitter)
        self.trainSettingsScroll.setObjectName(u"trainSettingsScroll")
        self.trainSettingsScroll.setWidgetResizable(True)
        self.trainSettingsScroll.setMinimumSize(QSize(280, 0))
        self.trainSettingsScroll.setMaximumSize(QSize(330, 16777215))
        self.trainSettings = QWidget()
        self.trainSettings.setObjectName(u"trainSettings")
        self.trainSettingsLayout = QVBoxLayout(self.trainSettings)
        self.trainSettingsLayout.setSpacing(6)
        self.trainSettingsLayout.setObjectName(u"trainSettingsLayout")
        self.trainSettingsLayout.setContentsMargins(4, -1, 4, -1)
        self.trainModelGroup = QGroupBox(self.trainSettings)
        self.trainModelGroup.setObjectName(u"trainModelGroup")
        self.trainModelGroupLayout = QVBoxLayout(self.trainModelGroup)
        self.trainModelGroupLayout.setSpacing(12)
        self.trainModelGroupLayout.setObjectName(u"trainModelGroupLayout")
        self.trainModelForm = QFormLayout()
        self.trainModelForm.setSpacing(6)
        self.trainModelForm.setObjectName(u"trainModelForm")
        self.trainBackboneComboLabel = QLabel(self.trainModelGroup)
        self.trainBackboneComboLabel.setObjectName(u"trainBackboneComboLabel")

        self.trainModelForm.setWidget(0, QFormLayout.ItemRole.LabelRole, self.trainBackboneComboLabel)

        self.trainBackboneCombo = QComboBox(self.trainModelGroup)
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.addItem("")
        self.trainBackboneCombo.setObjectName(u"trainBackboneCombo")

        self.trainModelForm.setWidget(0, QFormLayout.ItemRole.FieldRole, self.trainBackboneCombo)

        self.trainTeacherComboLabel = QLabel(self.trainModelGroup)
        self.trainTeacherComboLabel.setObjectName(u"trainTeacherComboLabel")

        self.trainModelForm.setWidget(1, QFormLayout.ItemRole.LabelRole, self.trainTeacherComboLabel)

        self.trainTeacherCombo = QComboBox(self.trainModelGroup)
        self.trainTeacherCombo.addItem("")
        self.trainTeacherCombo.setObjectName(u"trainTeacherCombo")

        self.trainModelForm.setWidget(1, QFormLayout.ItemRole.FieldRole, self.trainTeacherCombo)

        self.trainWeightModeComboLabel = QLabel(self.trainModelGroup)
        self.trainWeightModeComboLabel.setObjectName(u"trainWeightModeComboLabel")

        self.trainModelForm.setWidget(2, QFormLayout.ItemRole.LabelRole, self.trainWeightModeComboLabel)

        self.trainWeightModeCombo = QComboBox(self.trainModelGroup)
        self.trainWeightModeCombo.addItem("")
        self.trainWeightModeCombo.addItem("")
        self.trainWeightModeCombo.addItem("")
        self.trainWeightModeCombo.addItem("")
        self.trainWeightModeCombo.setObjectName(u"trainWeightModeCombo")

        self.trainModelForm.setWidget(2, QFormLayout.ItemRole.FieldRole, self.trainWeightModeCombo)


        self.trainModelGroupLayout.addLayout(self.trainModelForm)

        self.trainWeightsEdit = QLineEdit(self.trainModelGroup)
        self.trainWeightsEdit.setObjectName(u"trainWeightsEdit")

        self.trainModelGroupLayout.addWidget(self.trainWeightsEdit)

        self.trainBrowseWeightsButton = QPushButton(self.trainModelGroup)
        self.trainBrowseWeightsButton.setObjectName(u"trainBrowseWeightsButton")
        self.trainBrowseWeightsButton.setMinimumSize(QSize(0, 36))

        self.trainModelGroupLayout.addWidget(self.trainBrowseWeightsButton)


        self.trainSettingsLayout.addWidget(self.trainModelGroup)

        self.trainParametersGroup = QGroupBox(self.trainSettings)
        self.trainParametersGroup.setObjectName(u"trainParametersGroup")
        self.trainParametersGroupLayout = QVBoxLayout(self.trainParametersGroup)
        self.trainParametersGroupLayout.setSpacing(12)
        self.trainParametersGroupLayout.setObjectName(u"trainParametersGroupLayout")
        self.trainParametersForm = QFormLayout()
        self.trainParametersForm.setSpacing(6)
        self.trainParametersForm.setObjectName(u"trainParametersForm")
        self.trainEpochsSpinLabel = QLabel(self.trainParametersGroup)
        self.trainEpochsSpinLabel.setObjectName(u"trainEpochsSpinLabel")

        self.trainParametersForm.setWidget(0, QFormLayout.ItemRole.LabelRole, self.trainEpochsSpinLabel)

        self.trainEpochsSpin = QSpinBox(self.trainParametersGroup)
        self.trainEpochsSpin.setObjectName(u"trainEpochsSpin")
        self.trainEpochsSpin.setMinimum(0)
        self.trainEpochsSpin.setMaximum(10000)
        self.trainEpochsSpin.setValue(70)

        self.trainParametersForm.setWidget(0, QFormLayout.ItemRole.FieldRole, self.trainEpochsSpin)

        self.trainBatchSpinLabel = QLabel(self.trainParametersGroup)
        self.trainBatchSpinLabel.setObjectName(u"trainBatchSpinLabel")

        self.trainParametersForm.setWidget(1, QFormLayout.ItemRole.LabelRole, self.trainBatchSpinLabel)

        self.trainBatchSpin = QSpinBox(self.trainParametersGroup)
        self.trainBatchSpin.setObjectName(u"trainBatchSpin")
        self.trainBatchSpin.setMinimum(0)
        self.trainBatchSpin.setMaximum(10000)
        self.trainBatchSpin.setValue(16)

        self.trainParametersForm.setWidget(1, QFormLayout.ItemRole.FieldRole, self.trainBatchSpin)

        self.trainWorkersSpinLabel = QLabel(self.trainParametersGroup)
        self.trainWorkersSpinLabel.setObjectName(u"trainWorkersSpinLabel")

        self.trainParametersForm.setWidget(2, QFormLayout.ItemRole.LabelRole, self.trainWorkersSpinLabel)

        self.trainWorkersSpin = QSpinBox(self.trainParametersGroup)
        self.trainWorkersSpin.setObjectName(u"trainWorkersSpin")
        self.trainWorkersSpin.setMinimum(0)
        self.trainWorkersSpin.setMaximum(10000)
        self.trainWorkersSpin.setValue(4)

        self.trainParametersForm.setWidget(2, QFormLayout.ItemRole.FieldRole, self.trainWorkersSpin)

        self.trainImageSizeSpinLabel = QLabel(self.trainParametersGroup)
        self.trainImageSizeSpinLabel.setObjectName(u"trainImageSizeSpinLabel")

        self.trainParametersForm.setWidget(3, QFormLayout.ItemRole.LabelRole, self.trainImageSizeSpinLabel)

        self.trainImageSizeSpin = QSpinBox(self.trainParametersGroup)
        self.trainImageSizeSpin.setObjectName(u"trainImageSizeSpin")
        self.trainImageSizeSpin.setMinimum(0)
        self.trainImageSizeSpin.setMaximum(10000)
        self.trainImageSizeSpin.setValue(544)

        self.trainParametersForm.setWidget(3, QFormLayout.ItemRole.FieldRole, self.trainImageSizeSpin)

        self.trainSeedSpinLabel = QLabel(self.trainParametersGroup)
        self.trainSeedSpinLabel.setObjectName(u"trainSeedSpinLabel")

        self.trainParametersForm.setWidget(4, QFormLayout.ItemRole.LabelRole, self.trainSeedSpinLabel)

        self.trainSeedSpin = QSpinBox(self.trainParametersGroup)
        self.trainSeedSpin.setObjectName(u"trainSeedSpin")
        self.trainSeedSpin.setMinimum(0)
        self.trainSeedSpin.setMaximum(10000)
        self.trainSeedSpin.setValue(42)

        self.trainParametersForm.setWidget(4, QFormLayout.ItemRole.FieldRole, self.trainSeedSpin)

        self.trainDeviceComboLabel = QLabel(self.trainParametersGroup)
        self.trainDeviceComboLabel.setObjectName(u"trainDeviceComboLabel")

        self.trainParametersForm.setWidget(5, QFormLayout.ItemRole.LabelRole, self.trainDeviceComboLabel)

        self.trainDeviceCombo = QComboBox(self.trainParametersGroup)
        self.trainDeviceCombo.addItem("")
        self.trainDeviceCombo.addItem("")
        self.trainDeviceCombo.setObjectName(u"trainDeviceCombo")

        self.trainParametersForm.setWidget(5, QFormLayout.ItemRole.FieldRole, self.trainDeviceCombo)

        self.trainOptimizerComboLabel = QLabel(self.trainParametersGroup)
        self.trainOptimizerComboLabel.setObjectName(u"trainOptimizerComboLabel")

        self.trainParametersForm.setWidget(6, QFormLayout.ItemRole.LabelRole, self.trainOptimizerComboLabel)

        self.trainOptimizerCombo = QComboBox(self.trainParametersGroup)
        self.trainOptimizerCombo.addItem("")
        self.trainOptimizerCombo.setObjectName(u"trainOptimizerCombo")

        self.trainParametersForm.setWidget(6, QFormLayout.ItemRole.FieldRole, self.trainOptimizerCombo)

        self.trainLrSpinLabel = QLabel(self.trainParametersGroup)
        self.trainLrSpinLabel.setObjectName(u"trainLrSpinLabel")

        self.trainParametersForm.setWidget(7, QFormLayout.ItemRole.LabelRole, self.trainLrSpinLabel)

        self.trainLrSpin = QDoubleSpinBox(self.trainParametersGroup)
        self.trainLrSpin.setObjectName(u"trainLrSpin")
        self.trainLrSpin.setDecimals(4)
        self.trainLrSpin.setMaximum(1.000000000000000)
        self.trainLrSpin.setSingleStep(0.000100000000000)
        self.trainLrSpin.setValue(0.000400000000000)

        self.trainParametersForm.setWidget(7, QFormLayout.ItemRole.FieldRole, self.trainLrSpin)

        self.trainBackboneLrSpinLabel = QLabel(self.trainParametersGroup)
        self.trainBackboneLrSpinLabel.setObjectName(u"trainBackboneLrSpinLabel")

        self.trainParametersForm.setWidget(8, QFormLayout.ItemRole.LabelRole, self.trainBackboneLrSpinLabel)

        self.trainBackboneLrSpin = QDoubleSpinBox(self.trainParametersGroup)
        self.trainBackboneLrSpin.setObjectName(u"trainBackboneLrSpin")
        self.trainBackboneLrSpin.setDecimals(4)
        self.trainBackboneLrSpin.setMaximum(1.000000000000000)
        self.trainBackboneLrSpin.setSingleStep(0.000100000000000)
        self.trainBackboneLrSpin.setValue(0.000200000000000)

        self.trainParametersForm.setWidget(8, QFormLayout.ItemRole.FieldRole, self.trainBackboneLrSpin)

        self.trainWeightDecaySpinLabel = QLabel(self.trainParametersGroup)
        self.trainWeightDecaySpinLabel.setObjectName(u"trainWeightDecaySpinLabel")

        self.trainParametersForm.setWidget(9, QFormLayout.ItemRole.LabelRole, self.trainWeightDecaySpinLabel)

        self.trainWeightDecaySpin = QDoubleSpinBox(self.trainParametersGroup)
        self.trainWeightDecaySpin.setObjectName(u"trainWeightDecaySpin")
        self.trainWeightDecaySpin.setDecimals(4)
        self.trainWeightDecaySpin.setMaximum(1.000000000000000)
        self.trainWeightDecaySpin.setSingleStep(0.000100000000000)
        self.trainWeightDecaySpin.setValue(0.000100000000000)

        self.trainParametersForm.setWidget(9, QFormLayout.ItemRole.FieldRole, self.trainWeightDecaySpin)

        self.trainSchedulerComboLabel = QLabel(self.trainParametersGroup)
        self.trainSchedulerComboLabel.setObjectName(u"trainSchedulerComboLabel")

        self.trainParametersForm.setWidget(10, QFormLayout.ItemRole.LabelRole, self.trainSchedulerComboLabel)

        self.trainSchedulerCombo = QComboBox(self.trainParametersGroup)
        self.trainSchedulerCombo.addItem("")
        self.trainSchedulerCombo.setObjectName(u"trainSchedulerCombo")

        self.trainParametersForm.setWidget(10, QFormLayout.ItemRole.FieldRole, self.trainSchedulerCombo)

        self.trainWarmupSpinLabel = QLabel(self.trainParametersGroup)
        self.trainWarmupSpinLabel.setObjectName(u"trainWarmupSpinLabel")

        self.trainParametersForm.setWidget(11, QFormLayout.ItemRole.LabelRole, self.trainWarmupSpinLabel)

        self.trainWarmupSpin = QSpinBox(self.trainParametersGroup)
        self.trainWarmupSpin.setObjectName(u"trainWarmupSpin")
        self.trainWarmupSpin.setMinimum(0)
        self.trainWarmupSpin.setMaximum(10000)
        self.trainWarmupSpin.setValue(2000)

        self.trainParametersForm.setWidget(11, QFormLayout.ItemRole.FieldRole, self.trainWarmupSpin)


        self.trainParametersGroupLayout.addLayout(self.trainParametersForm)

        self.trainFlagsLayout = QHBoxLayout()
        self.trainFlagsLayout.setSpacing(12)
        self.trainFlagsLayout.setObjectName(u"trainFlagsLayout")
        self.trainAmpCheck = QCheckBox(self.trainParametersGroup)
        self.trainAmpCheck.setObjectName(u"trainAmpCheck")
        self.trainAmpCheck.setChecked(True)

        self.trainFlagsLayout.addWidget(self.trainAmpCheck)

        self.trainEmaCheck = QCheckBox(self.trainParametersGroup)
        self.trainEmaCheck.setObjectName(u"trainEmaCheck")
        self.trainEmaCheck.setChecked(True)

        self.trainFlagsLayout.addWidget(self.trainEmaCheck)

        self.trainAugmentationCheck = QCheckBox(self.trainParametersGroup)
        self.trainAugmentationCheck.setObjectName(u"trainAugmentationCheck")
        self.trainAugmentationCheck.setChecked(True)

        self.trainFlagsLayout.addWidget(self.trainAugmentationCheck)


        self.trainParametersGroupLayout.addLayout(self.trainFlagsLayout)

        self.trainAdvancedButton = QPushButton(self.trainParametersGroup)
        self.trainAdvancedButton.setObjectName(u"trainAdvancedButton")
        self.trainAdvancedButton.setMinimumSize(QSize(0, 36))

        self.trainParametersGroupLayout.addWidget(self.trainAdvancedButton)


        self.trainSettingsLayout.addWidget(self.trainParametersGroup)

        self.trainOutputGroup = QGroupBox(self.trainSettings)
        self.trainOutputGroup.setObjectName(u"trainOutputGroup")
        self.trainOutputGroupLayout = QVBoxLayout(self.trainOutputGroup)
        self.trainOutputGroupLayout.setSpacing(12)
        self.trainOutputGroupLayout.setObjectName(u"trainOutputGroupLayout")
        self.trainRunNameEdit = QLineEdit(self.trainOutputGroup)
        self.trainRunNameEdit.setObjectName(u"trainRunNameEdit")

        self.trainOutputGroupLayout.addWidget(self.trainRunNameEdit)

        self.trainOutputRootEdit = QLineEdit(self.trainOutputGroup)
        self.trainOutputRootEdit.setObjectName(u"trainOutputRootEdit")

        self.trainOutputGroupLayout.addWidget(self.trainOutputRootEdit)

        self.trainOutputHint = QLabel(self.trainOutputGroup)
        self.trainOutputHint.setObjectName(u"trainOutputHint")
        self.trainOutputHint.setWordWrap(True)

        self.trainOutputGroupLayout.addWidget(self.trainOutputHint)

        self.trainOutputBrowseButton = QPushButton(self.trainOutputGroup)
        self.trainOutputBrowseButton.setObjectName(u"trainOutputBrowseButton")
        self.trainOutputBrowseButton.setMinimumSize(QSize(0, 36))

        self.trainOutputGroupLayout.addWidget(self.trainOutputBrowseButton)


        self.trainSettingsLayout.addWidget(self.trainOutputGroup)

        self.trainControlsSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.trainSettingsLayout.addItem(self.trainControlsSpace)

        self.trainSettingsScroll.setWidget(self.trainSettings)
        self.trainSplitter.addWidget(self.trainSettingsScroll)
        self.trainDashboard = QWidget(self.trainSplitter)
        self.trainDashboard.setObjectName(u"trainDashboard")
        self.trainDashboardLayout = QVBoxLayout(self.trainDashboard)
        self.trainDashboardLayout.setSpacing(12)
        self.trainDashboardLayout.setObjectName(u"trainDashboardLayout")
        self.trainDashboardLayout.setContentsMargins(0, 0, 0, 0)
        self.trainActionsLayout = QHBoxLayout()
        self.trainActionsLayout.setObjectName(u"trainActionsLayout")
        self.trainRunButton = QPushButton(self.trainDashboard)
        self.trainRunButton.setObjectName(u"trainRunButton")
        self.trainRunButton.setMinimumSize(QSize(0, 36))

        self.trainActionsLayout.addWidget(self.trainRunButton)

        self.trainStopButton = QPushButton(self.trainDashboard)
        self.trainStopButton.setObjectName(u"trainStopButton")
        self.trainStopButton.setMinimumSize(QSize(0, 36))
        self.trainStopButton.setEnabled(False)

        self.trainActionsLayout.addWidget(self.trainStopButton)


        self.trainDashboardLayout.addLayout(self.trainActionsLayout)

        self.trainMetricsLayout = QHBoxLayout()
        self.trainMetricsLayout.setSpacing(12)
        self.trainMetricsLayout.setObjectName(u"trainMetricsLayout")
        self.trainEpochCard = QFrame(self.trainDashboard)
        self.trainEpochCard.setObjectName(u"trainEpochCard")
        self.trainEpochCardLayout = QVBoxLayout(self.trainEpochCard)
        self.trainEpochCardLayout.setSpacing(4)
        self.trainEpochCardLayout.setObjectName(u"trainEpochCardLayout")
        self.trainEpochCardLayout.setContentsMargins(8, 8, 8, 8)
        self.trainEpochCardTitle = QLabel(self.trainEpochCard)
        self.trainEpochCardTitle.setObjectName(u"trainEpochCardTitle")

        self.trainEpochCardLayout.addWidget(self.trainEpochCardTitle)

        self.trainEpochCardValue = QLabel(self.trainEpochCard)
        self.trainEpochCardValue.setObjectName(u"trainEpochCardValue")

        self.trainEpochCardLayout.addWidget(self.trainEpochCardValue)


        self.trainMetricsLayout.addWidget(self.trainEpochCard)

        self.trainLossCard = QFrame(self.trainDashboard)
        self.trainLossCard.setObjectName(u"trainLossCard")
        self.trainLossCardLayout = QVBoxLayout(self.trainLossCard)
        self.trainLossCardLayout.setSpacing(4)
        self.trainLossCardLayout.setObjectName(u"trainLossCardLayout")
        self.trainLossCardLayout.setContentsMargins(8, 8, 8, 8)
        self.trainLossCardTitle = QLabel(self.trainLossCard)
        self.trainLossCardTitle.setObjectName(u"trainLossCardTitle")

        self.trainLossCardLayout.addWidget(self.trainLossCardTitle)

        self.trainLossCardValue = QLabel(self.trainLossCard)
        self.trainLossCardValue.setObjectName(u"trainLossCardValue")

        self.trainLossCardLayout.addWidget(self.trainLossCardValue)


        self.trainMetricsLayout.addWidget(self.trainLossCard)

        self.trainMapCard = QFrame(self.trainDashboard)
        self.trainMapCard.setObjectName(u"trainMapCard")
        self.trainMapCardLayout = QVBoxLayout(self.trainMapCard)
        self.trainMapCardLayout.setSpacing(4)
        self.trainMapCardLayout.setObjectName(u"trainMapCardLayout")
        self.trainMapCardLayout.setContentsMargins(8, 8, 8, 8)
        self.trainMapCardTitle = QLabel(self.trainMapCard)
        self.trainMapCardTitle.setObjectName(u"trainMapCardTitle")

        self.trainMapCardLayout.addWidget(self.trainMapCardTitle)

        self.trainMapCardValue = QLabel(self.trainMapCard)
        self.trainMapCardValue.setObjectName(u"trainMapCardValue")

        self.trainMapCardLayout.addWidget(self.trainMapCardValue)


        self.trainMetricsLayout.addWidget(self.trainMapCard)

        self.trainEtaCard = QFrame(self.trainDashboard)
        self.trainEtaCard.setObjectName(u"trainEtaCard")
        self.trainEtaCardLayout = QVBoxLayout(self.trainEtaCard)
        self.trainEtaCardLayout.setSpacing(4)
        self.trainEtaCardLayout.setObjectName(u"trainEtaCardLayout")
        self.trainEtaCardLayout.setContentsMargins(8, 8, 8, 8)
        self.trainEtaCardTitle = QLabel(self.trainEtaCard)
        self.trainEtaCardTitle.setObjectName(u"trainEtaCardTitle")

        self.trainEtaCardLayout.addWidget(self.trainEtaCardTitle)

        self.trainEtaCardValue = QLabel(self.trainEtaCard)
        self.trainEtaCardValue.setObjectName(u"trainEtaCardValue")

        self.trainEtaCardLayout.addWidget(self.trainEtaCardValue)


        self.trainMetricsLayout.addWidget(self.trainEtaCard)


        self.trainDashboardLayout.addLayout(self.trainMetricsLayout)

        self.trainProgressBar = QProgressBar(self.trainDashboard)
        self.trainProgressBar.setObjectName(u"trainProgressBar")
        self.trainProgressBar.setValue(0)

        self.trainDashboardLayout.addWidget(self.trainProgressBar)

        self.trainDashboardTabs = QTabWidget(self.trainDashboard)
        self.trainDashboardTabs.setObjectName(u"trainDashboardTabs")
        self.trainChartsTab = QWidget()
        self.trainChartsTab.setObjectName(u"trainChartsTab")
        self.trainChartsTabLayout = QVBoxLayout(self.trainChartsTab)
        self.trainChartsTabLayout.setSpacing(12)
        self.trainChartsTabLayout.setObjectName(u"trainChartsTabLayout")
        self.trainLossChart = QFrame(self.trainChartsTab)
        self.trainLossChart.setObjectName(u"trainLossChart")
        self.trainLossChartLayout = QVBoxLayout(self.trainLossChart)
        self.trainLossChartLayout.setSpacing(12)
        self.trainLossChartLayout.setObjectName(u"trainLossChartLayout")
        self.trainLossChartTopSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.trainLossChartLayout.addItem(self.trainLossChartTopSpace)

        self.trainLossChartTitle = QLabel(self.trainLossChart)
        self.trainLossChartTitle.setObjectName(u"trainLossChartTitle")
        self.trainLossChartTitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.trainLossChartLayout.addWidget(self.trainLossChartTitle)

        self.trainLossChartHint = QLabel(self.trainLossChart)
        self.trainLossChartHint.setObjectName(u"trainLossChartHint")
        self.trainLossChartHint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.trainLossChartHint.setWordWrap(True)

        self.trainLossChartLayout.addWidget(self.trainLossChartHint)

        self.trainLossChartBottomSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.trainLossChartLayout.addItem(self.trainLossChartBottomSpace)


        self.trainChartsTabLayout.addWidget(self.trainLossChart)

        self.trainMetricsChart = QFrame(self.trainChartsTab)
        self.trainMetricsChart.setObjectName(u"trainMetricsChart")
        self.trainMetricsChartLayout = QVBoxLayout(self.trainMetricsChart)
        self.trainMetricsChartLayout.setSpacing(12)
        self.trainMetricsChartLayout.setObjectName(u"trainMetricsChartLayout")
        self.trainMetricsChartTopSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.trainMetricsChartLayout.addItem(self.trainMetricsChartTopSpace)

        self.trainMetricsChartTitle = QLabel(self.trainMetricsChart)
        self.trainMetricsChartTitle.setObjectName(u"trainMetricsChartTitle")
        self.trainMetricsChartTitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.trainMetricsChartLayout.addWidget(self.trainMetricsChartTitle)

        self.trainMetricsChartHint = QLabel(self.trainMetricsChart)
        self.trainMetricsChartHint.setObjectName(u"trainMetricsChartHint")
        self.trainMetricsChartHint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.trainMetricsChartHint.setWordWrap(True)

        self.trainMetricsChartLayout.addWidget(self.trainMetricsChartHint)

        self.trainMetricsChartBottomSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.trainMetricsChartLayout.addItem(self.trainMetricsChartBottomSpace)


        self.trainChartsTabLayout.addWidget(self.trainMetricsChart)

        self.trainDashboardTabs.addTab(self.trainChartsTab, "")
        self.trainHistoryTab = QWidget()
        self.trainHistoryTab.setObjectName(u"trainHistoryTab")
        self.trainHistoryTabLayout = QVBoxLayout(self.trainHistoryTab)
        self.trainHistoryTabLayout.setSpacing(12)
        self.trainHistoryTabLayout.setObjectName(u"trainHistoryTabLayout")
        self.trainHistoryTable = QTableWidget(self.trainHistoryTab)
        if (self.trainHistoryTable.columnCount() < 9):
            self.trainHistoryTable.setColumnCount(9)
        __qtablewidgetitem = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(4, __qtablewidgetitem4)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(5, __qtablewidgetitem5)
        __qtablewidgetitem6 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(6, __qtablewidgetitem6)
        __qtablewidgetitem7 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(7, __qtablewidgetitem7)
        __qtablewidgetitem8 = QTableWidgetItem()
        self.trainHistoryTable.setHorizontalHeaderItem(8, __qtablewidgetitem8)
        self.trainHistoryTable.setObjectName(u"trainHistoryTable")
        self.trainHistoryTable.setAlternatingRowColors(True)
        self.trainHistoryTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.trainHistoryTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.trainHistoryTable.setRowCount(0)
        self.trainHistoryTable.setColumnCount(9)
        self.trainHistoryTable.horizontalHeader().setStretchLastSection(True)
        self.trainHistoryTable.verticalHeader().setVisible(False)

        self.trainHistoryTabLayout.addWidget(self.trainHistoryTable)

        self.trainDashboardTabs.addTab(self.trainHistoryTab, "")
        self.trainConfigTab = QWidget()
        self.trainConfigTab.setObjectName(u"trainConfigTab")
        self.trainConfigTabLayout = QVBoxLayout(self.trainConfigTab)
        self.trainConfigTabLayout.setSpacing(12)
        self.trainConfigTabLayout.setObjectName(u"trainConfigTabLayout")
        self.trainConfigPreview = QPlainTextEdit(self.trainConfigTab)
        self.trainConfigPreview.setObjectName(u"trainConfigPreview")
        self.trainConfigPreview.setReadOnly(True)

        self.trainConfigTabLayout.addWidget(self.trainConfigPreview)

        self.trainDashboardTabs.addTab(self.trainConfigTab, "")
        self.trainConsoleTab = QWidget()
        self.trainConsoleTab.setObjectName(u"trainConsoleTab")
        self.trainConsoleTabLayout = QVBoxLayout(self.trainConsoleTab)
        self.trainConsoleTabLayout.setObjectName(u"trainConsoleTabLayout")
        self.trainConsoleGroup = QGroupBox(self.trainConsoleTab)
        self.trainConsoleGroup.setObjectName(u"trainConsoleGroup")
        self.trainConsoleGroupLayout = QVBoxLayout(self.trainConsoleGroup)
        self.trainConsoleGroupLayout.setSpacing(12)
        self.trainConsoleGroupLayout.setObjectName(u"trainConsoleGroupLayout")
        self.trainConsoleEdit = QPlainTextEdit(self.trainConsoleGroup)
        self.trainConsoleEdit.setObjectName(u"trainConsoleEdit")
        self.trainConsoleEdit.setReadOnly(True)

        self.trainConsoleGroupLayout.addWidget(self.trainConsoleEdit)


        self.trainConsoleTabLayout.addWidget(self.trainConsoleGroup)

        self.trainDashboardTabs.addTab(self.trainConsoleTab, "")

        self.trainDashboardLayout.addWidget(self.trainDashboardTabs)

        self.trainSplitter.addWidget(self.trainDashboard)

        self.trainTabLayout.addWidget(self.trainSplitter)

        self.workflowTabs.addTab(self.trainTab, "")
        self.evalTab = QWidget()
        self.evalTab.setObjectName(u"evalTab")
        self.evalTabLayout = QVBoxLayout(self.evalTab)
        self.evalTabLayout.setSpacing(12)
        self.evalTabLayout.setObjectName(u"evalTabLayout")
        self.evalSplitter = QSplitter(self.evalTab)
        self.evalSplitter.setObjectName(u"evalSplitter")
        self.evalSplitter.setOrientation(Qt.Orientation.Horizontal)
        self.evalSettingsScroll = QScrollArea(self.evalSplitter)
        self.evalSettingsScroll.setObjectName(u"evalSettingsScroll")
        self.evalSettingsScroll.setWidgetResizable(True)
        self.evalSettingsScroll.setMinimumSize(QSize(280, 0))
        self.evalSettingsScroll.setMaximumSize(QSize(330, 16777215))
        self.evalSettings = QWidget()
        self.evalSettings.setObjectName(u"evalSettings")
        self.evalSettingsLayout = QVBoxLayout(self.evalSettings)
        self.evalSettingsLayout.setSpacing(6)
        self.evalSettingsLayout.setObjectName(u"evalSettingsLayout")
        self.evalSettingsLayout.setContentsMargins(4, -1, 4, -1)
        self.evalModelGroup = QGroupBox(self.evalSettings)
        self.evalModelGroup.setObjectName(u"evalModelGroup")
        self.evalModelGroupLayout = QVBoxLayout(self.evalModelGroup)
        self.evalModelGroupLayout.setSpacing(12)
        self.evalModelGroupLayout.setObjectName(u"evalModelGroupLayout")
        self.evalWeightsEdit = QLineEdit(self.evalModelGroup)
        self.evalWeightsEdit.setObjectName(u"evalWeightsEdit")

        self.evalModelGroupLayout.addWidget(self.evalWeightsEdit)

        self.evalBrowseWeightsButton = QPushButton(self.evalModelGroup)
        self.evalBrowseWeightsButton.setObjectName(u"evalBrowseWeightsButton")
        self.evalBrowseWeightsButton.setMinimumSize(QSize(0, 36))

        self.evalModelGroupLayout.addWidget(self.evalBrowseWeightsButton)

        self.evalModelForm = QFormLayout()
        self.evalModelForm.setSpacing(6)
        self.evalModelForm.setObjectName(u"evalModelForm")
        self.evalBackboneComboLabel = QLabel(self.evalModelGroup)
        self.evalBackboneComboLabel.setObjectName(u"evalBackboneComboLabel")

        self.evalModelForm.setWidget(0, QFormLayout.ItemRole.LabelRole, self.evalBackboneComboLabel)

        self.evalBackboneCombo = QComboBox(self.evalModelGroup)
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.addItem("")
        self.evalBackboneCombo.setObjectName(u"evalBackboneCombo")

        self.evalModelForm.setWidget(0, QFormLayout.ItemRole.FieldRole, self.evalBackboneCombo)


        self.evalModelGroupLayout.addLayout(self.evalModelForm)


        self.evalSettingsLayout.addWidget(self.evalModelGroup)

        self.evalParametersGroup = QGroupBox(self.evalSettings)
        self.evalParametersGroup.setObjectName(u"evalParametersGroup")
        self.evalParametersGroupLayout = QVBoxLayout(self.evalParametersGroup)
        self.evalParametersGroupLayout.setSpacing(12)
        self.evalParametersGroupLayout.setObjectName(u"evalParametersGroupLayout")
        self.evalParametersForm = QFormLayout()
        self.evalParametersForm.setSpacing(6)
        self.evalParametersForm.setObjectName(u"evalParametersForm")
        self.evalSplitComboLabel = QLabel(self.evalParametersGroup)
        self.evalSplitComboLabel.setObjectName(u"evalSplitComboLabel")

        self.evalParametersForm.setWidget(0, QFormLayout.ItemRole.LabelRole, self.evalSplitComboLabel)

        self.evalSplitCombo = QComboBox(self.evalParametersGroup)
        self.evalSplitCombo.addItem("")
        self.evalSplitCombo.setObjectName(u"evalSplitCombo")
        self.evalSplitCombo.setEnabled(False)

        self.evalParametersForm.setWidget(0, QFormLayout.ItemRole.FieldRole, self.evalSplitCombo)

        self.evalBatchSpinLabel = QLabel(self.evalParametersGroup)
        self.evalBatchSpinLabel.setObjectName(u"evalBatchSpinLabel")

        self.evalParametersForm.setWidget(1, QFormLayout.ItemRole.LabelRole, self.evalBatchSpinLabel)

        self.evalBatchSpin = QSpinBox(self.evalParametersGroup)
        self.evalBatchSpin.setObjectName(u"evalBatchSpin")
        self.evalBatchSpin.setMinimum(0)
        self.evalBatchSpin.setMaximum(10000)
        self.evalBatchSpin.setValue(8)

        self.evalParametersForm.setWidget(1, QFormLayout.ItemRole.FieldRole, self.evalBatchSpin)

        self.evalWorkersSpinLabel = QLabel(self.evalParametersGroup)
        self.evalWorkersSpinLabel.setObjectName(u"evalWorkersSpinLabel")

        self.evalParametersForm.setWidget(2, QFormLayout.ItemRole.LabelRole, self.evalWorkersSpinLabel)

        self.evalWorkersSpin = QSpinBox(self.evalParametersGroup)
        self.evalWorkersSpin.setObjectName(u"evalWorkersSpin")
        self.evalWorkersSpin.setMinimum(0)
        self.evalWorkersSpin.setMaximum(10000)
        self.evalWorkersSpin.setValue(4)

        self.evalParametersForm.setWidget(2, QFormLayout.ItemRole.FieldRole, self.evalWorkersSpin)

        self.evalImageSizeSpinLabel = QLabel(self.evalParametersGroup)
        self.evalImageSizeSpinLabel.setObjectName(u"evalImageSizeSpinLabel")

        self.evalParametersForm.setWidget(3, QFormLayout.ItemRole.LabelRole, self.evalImageSizeSpinLabel)

        self.evalImageSizeSpin = QSpinBox(self.evalParametersGroup)
        self.evalImageSizeSpin.setObjectName(u"evalImageSizeSpin")
        self.evalImageSizeSpin.setMinimum(0)
        self.evalImageSizeSpin.setMaximum(10000)
        self.evalImageSizeSpin.setValue(544)

        self.evalParametersForm.setWidget(3, QFormLayout.ItemRole.FieldRole, self.evalImageSizeSpin)

        self.evalSeedSpinLabel = QLabel(self.evalParametersGroup)
        self.evalSeedSpinLabel.setObjectName(u"evalSeedSpinLabel")

        self.evalParametersForm.setWidget(4, QFormLayout.ItemRole.LabelRole, self.evalSeedSpinLabel)

        self.evalSeedSpin = QSpinBox(self.evalParametersGroup)
        self.evalSeedSpin.setObjectName(u"evalSeedSpin")
        self.evalSeedSpin.setMinimum(0)
        self.evalSeedSpin.setMaximum(10000)
        self.evalSeedSpin.setValue(42)

        self.evalParametersForm.setWidget(4, QFormLayout.ItemRole.FieldRole, self.evalSeedSpin)

        self.evalDeviceComboLabel = QLabel(self.evalParametersGroup)
        self.evalDeviceComboLabel.setObjectName(u"evalDeviceComboLabel")

        self.evalParametersForm.setWidget(5, QFormLayout.ItemRole.LabelRole, self.evalDeviceComboLabel)

        self.evalDeviceCombo = QComboBox(self.evalParametersGroup)
        self.evalDeviceCombo.addItem("")
        self.evalDeviceCombo.addItem("")
        self.evalDeviceCombo.setObjectName(u"evalDeviceCombo")

        self.evalParametersForm.setWidget(5, QFormLayout.ItemRole.FieldRole, self.evalDeviceCombo)

        self.evalConfSpinLabel = QLabel(self.evalParametersGroup)
        self.evalConfSpinLabel.setObjectName(u"evalConfSpinLabel")

        self.evalParametersForm.setWidget(6, QFormLayout.ItemRole.LabelRole, self.evalConfSpinLabel)

        self.evalConfSpin = QDoubleSpinBox(self.evalParametersGroup)
        self.evalConfSpin.setObjectName(u"evalConfSpin")
        self.evalConfSpin.setDecimals(4)
        self.evalConfSpin.setMaximum(1.000000000000000)
        self.evalConfSpin.setSingleStep(0.000100000000000)
        self.evalConfSpin.setValue(0.500000000000000)

        self.evalParametersForm.setWidget(6, QFormLayout.ItemRole.FieldRole, self.evalConfSpin)

        self.evalIouSpinLabel = QLabel(self.evalParametersGroup)
        self.evalIouSpinLabel.setObjectName(u"evalIouSpinLabel")

        self.evalParametersForm.setWidget(7, QFormLayout.ItemRole.LabelRole, self.evalIouSpinLabel)

        self.evalIouSpin = QDoubleSpinBox(self.evalParametersGroup)
        self.evalIouSpin.setObjectName(u"evalIouSpin")
        self.evalIouSpin.setDecimals(4)
        self.evalIouSpin.setMaximum(1.000000000000000)
        self.evalIouSpin.setSingleStep(0.000100000000000)
        self.evalIouSpin.setValue(0.500000000000000)

        self.evalParametersForm.setWidget(7, QFormLayout.ItemRole.FieldRole, self.evalIouSpin)


        self.evalParametersGroupLayout.addLayout(self.evalParametersForm)

        self.evalThresholdHint = QLabel(self.evalParametersGroup)
        self.evalThresholdHint.setObjectName(u"evalThresholdHint")
        self.evalThresholdHint.setWordWrap(True)

        self.evalParametersGroupLayout.addWidget(self.evalThresholdHint)


        self.evalSettingsLayout.addWidget(self.evalParametersGroup)

        self.evalOutputGroup = QGroupBox(self.evalSettings)
        self.evalOutputGroup.setObjectName(u"evalOutputGroup")
        self.evalOutputGroupLayout = QVBoxLayout(self.evalOutputGroup)
        self.evalOutputGroupLayout.setSpacing(12)
        self.evalOutputGroupLayout.setObjectName(u"evalOutputGroupLayout")
        self.evalRunNameEdit = QLineEdit(self.evalOutputGroup)
        self.evalRunNameEdit.setObjectName(u"evalRunNameEdit")

        self.evalOutputGroupLayout.addWidget(self.evalRunNameEdit)

        self.evalOutputRootEdit = QLineEdit(self.evalOutputGroup)
        self.evalOutputRootEdit.setObjectName(u"evalOutputRootEdit")

        self.evalOutputGroupLayout.addWidget(self.evalOutputRootEdit)

        self.evalOutputHint = QLabel(self.evalOutputGroup)
        self.evalOutputHint.setObjectName(u"evalOutputHint")
        self.evalOutputHint.setWordWrap(True)

        self.evalOutputGroupLayout.addWidget(self.evalOutputHint)

        self.evalOutputBrowseButton = QPushButton(self.evalOutputGroup)
        self.evalOutputBrowseButton.setObjectName(u"evalOutputBrowseButton")
        self.evalOutputBrowseButton.setMinimumSize(QSize(0, 36))

        self.evalOutputGroupLayout.addWidget(self.evalOutputBrowseButton)


        self.evalSettingsLayout.addWidget(self.evalOutputGroup)

        self.evalExportButton = QPushButton(self.evalSettings)
        self.evalExportButton.setObjectName(u"evalExportButton")
        self.evalExportButton.setMinimumSize(QSize(0, 36))

        self.evalSettingsLayout.addWidget(self.evalExportButton)

        self.evalControlsSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.evalSettingsLayout.addItem(self.evalControlsSpace)

        self.evalSettingsScroll.setWidget(self.evalSettings)
        self.evalSplitter.addWidget(self.evalSettingsScroll)
        self.evalDashboard = QWidget(self.evalSplitter)
        self.evalDashboard.setObjectName(u"evalDashboard")
        self.evalDashboardLayout = QVBoxLayout(self.evalDashboard)
        self.evalDashboardLayout.setSpacing(8)
        self.evalDashboardLayout.setObjectName(u"evalDashboardLayout")
        self.evalDashboardLayout.setContentsMargins(0, 0, 0, 0)
        self.evalActionsLayout = QHBoxLayout()
        self.evalActionsLayout.setObjectName(u"evalActionsLayout")
        self.evalRunButton = QPushButton(self.evalDashboard)
        self.evalRunButton.setObjectName(u"evalRunButton")
        self.evalRunButton.setMinimumSize(QSize(0, 36))

        self.evalActionsLayout.addWidget(self.evalRunButton)

        self.evalStopButton = QPushButton(self.evalDashboard)
        self.evalStopButton.setObjectName(u"evalStopButton")
        self.evalStopButton.setMinimumSize(QSize(0, 36))
        self.evalStopButton.setEnabled(False)

        self.evalActionsLayout.addWidget(self.evalStopButton)


        self.evalDashboardLayout.addLayout(self.evalActionsLayout)

        self.evalMetricsLayout = QHBoxLayout()
        self.evalMetricsLayout.setSpacing(12)
        self.evalMetricsLayout.setObjectName(u"evalMetricsLayout")
        self.evalMapCard = QFrame(self.evalDashboard)
        self.evalMapCard.setObjectName(u"evalMapCard")
        self.evalMapCardLayout = QVBoxLayout(self.evalMapCard)
        self.evalMapCardLayout.setSpacing(4)
        self.evalMapCardLayout.setObjectName(u"evalMapCardLayout")
        self.evalMapCardLayout.setContentsMargins(8, 8, 8, 8)
        self.evalMapCardTitle = QLabel(self.evalMapCard)
        self.evalMapCardTitle.setObjectName(u"evalMapCardTitle")

        self.evalMapCardLayout.addWidget(self.evalMapCardTitle)

        self.evalMapCardValue = QLabel(self.evalMapCard)
        self.evalMapCardValue.setObjectName(u"evalMapCardValue")

        self.evalMapCardLayout.addWidget(self.evalMapCardValue)


        self.evalMetricsLayout.addWidget(self.evalMapCard)

        self.evalPrecisionCard = QFrame(self.evalDashboard)
        self.evalPrecisionCard.setObjectName(u"evalPrecisionCard")
        self.evalPrecisionCardLayout = QVBoxLayout(self.evalPrecisionCard)
        self.evalPrecisionCardLayout.setSpacing(4)
        self.evalPrecisionCardLayout.setObjectName(u"evalPrecisionCardLayout")
        self.evalPrecisionCardLayout.setContentsMargins(8, 8, 8, 8)
        self.evalPrecisionCardTitle = QLabel(self.evalPrecisionCard)
        self.evalPrecisionCardTitle.setObjectName(u"evalPrecisionCardTitle")

        self.evalPrecisionCardLayout.addWidget(self.evalPrecisionCardTitle)

        self.evalPrecisionCardValue = QLabel(self.evalPrecisionCard)
        self.evalPrecisionCardValue.setObjectName(u"evalPrecisionCardValue")

        self.evalPrecisionCardLayout.addWidget(self.evalPrecisionCardValue)


        self.evalMetricsLayout.addWidget(self.evalPrecisionCard)

        self.evalRecallCard = QFrame(self.evalDashboard)
        self.evalRecallCard.setObjectName(u"evalRecallCard")
        self.evalRecallCardLayout = QVBoxLayout(self.evalRecallCard)
        self.evalRecallCardLayout.setSpacing(4)
        self.evalRecallCardLayout.setObjectName(u"evalRecallCardLayout")
        self.evalRecallCardLayout.setContentsMargins(8, 8, 8, 8)
        self.evalRecallCardTitle = QLabel(self.evalRecallCard)
        self.evalRecallCardTitle.setObjectName(u"evalRecallCardTitle")

        self.evalRecallCardLayout.addWidget(self.evalRecallCardTitle)

        self.evalRecallCardValue = QLabel(self.evalRecallCard)
        self.evalRecallCardValue.setObjectName(u"evalRecallCardValue")

        self.evalRecallCardLayout.addWidget(self.evalRecallCardValue)


        self.evalMetricsLayout.addWidget(self.evalRecallCard)

        self.evalF1Card = QFrame(self.evalDashboard)
        self.evalF1Card.setObjectName(u"evalF1Card")
        self.evalF1CardLayout = QVBoxLayout(self.evalF1Card)
        self.evalF1CardLayout.setSpacing(4)
        self.evalF1CardLayout.setObjectName(u"evalF1CardLayout")
        self.evalF1CardLayout.setContentsMargins(8, 8, 8, 8)
        self.evalF1CardTitle = QLabel(self.evalF1Card)
        self.evalF1CardTitle.setObjectName(u"evalF1CardTitle")

        self.evalF1CardLayout.addWidget(self.evalF1CardTitle)

        self.evalF1CardValue = QLabel(self.evalF1Card)
        self.evalF1CardValue.setObjectName(u"evalF1CardValue")

        self.evalF1CardLayout.addWidget(self.evalF1CardValue)


        self.evalMetricsLayout.addWidget(self.evalF1Card)


        self.evalDashboardLayout.addLayout(self.evalMetricsLayout)

        self.evalProgressBar = QProgressBar(self.evalDashboard)
        self.evalProgressBar.setObjectName(u"evalProgressBar")
        self.evalProgressBar.setValue(0)

        self.evalDashboardLayout.addWidget(self.evalProgressBar)

        self.evalDashboardTabs = QTabWidget(self.evalDashboard)
        self.evalDashboardTabs.setObjectName(u"evalDashboardTabs")
        self.evalOverviewTab = QWidget()
        self.evalOverviewTab.setObjectName(u"evalOverviewTab")
        self.evalOverviewLayout = QVBoxLayout(self.evalOverviewTab)
        self.evalOverviewLayout.setObjectName(u"evalOverviewLayout")
        self.evalOverviewLayout.setContentsMargins(6, 6, 6, 6)
        self.evalOverviewSplitter = QSplitter(self.evalOverviewTab)
        self.evalOverviewSplitter.setObjectName(u"evalOverviewSplitter")
        self.evalOverviewSplitter.setOrientation(Qt.Orientation.Vertical)
        self.evalOverviewSplitter.setChildrenCollapsible(False)
        self.evalChartsPanel = QWidget(self.evalOverviewSplitter)
        self.evalChartsPanel.setObjectName(u"evalChartsPanel")
        self.evalChartsLayout = QHBoxLayout(self.evalChartsPanel)
        self.evalChartsLayout.setObjectName(u"evalChartsLayout")
        self.evalChartsLayout.setContentsMargins(0, 0, 0, 0)
        self.evalCurvesTab = QGroupBox(self.evalChartsPanel)
        self.evalCurvesTab.setObjectName(u"evalCurvesTab")
        self.evalCurvesTabLayout = QVBoxLayout(self.evalCurvesTab)
        self.evalCurvesTabLayout.setSpacing(6)
        self.evalCurvesTabLayout.setObjectName(u"evalCurvesTabLayout")
        self.evalCurveSelectorLayout = QHBoxLayout()
        self.evalCurveSelectorLayout.setSpacing(12)
        self.evalCurveSelectorLayout.setObjectName(u"evalCurveSelectorLayout")
        self.evalCurveTypeCombo = QComboBox(self.evalCurvesTab)
        self.evalCurveTypeCombo.addItem("")
        self.evalCurveTypeCombo.addItem("")
        self.evalCurveTypeCombo.addItem("")
        self.evalCurveTypeCombo.addItem("")
        self.evalCurveTypeCombo.setObjectName(u"evalCurveTypeCombo")

        self.evalCurveSelectorLayout.addWidget(self.evalCurveTypeCombo)

        self.evalCurveClassCombo = QComboBox(self.evalCurvesTab)
        self.evalCurveClassCombo.addItem("")
        self.evalCurveClassCombo.setObjectName(u"evalCurveClassCombo")

        self.evalCurveSelectorLayout.addWidget(self.evalCurveClassCombo)


        self.evalCurvesTabLayout.addLayout(self.evalCurveSelectorLayout)

        self.evalCurveCanvas = QFrame(self.evalCurvesTab)
        self.evalCurveCanvas.setObjectName(u"evalCurveCanvas")
        self.evalCurveCanvasLayout = QVBoxLayout(self.evalCurveCanvas)
        self.evalCurveCanvasLayout.setSpacing(12)
        self.evalCurveCanvasLayout.setObjectName(u"evalCurveCanvasLayout")
        self.evalCurveCanvasTopSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.evalCurveCanvasLayout.addItem(self.evalCurveCanvasTopSpace)

        self.evalCurveCanvasTitle = QLabel(self.evalCurveCanvas)
        self.evalCurveCanvasTitle.setObjectName(u"evalCurveCanvasTitle")
        self.evalCurveCanvasTitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.evalCurveCanvasLayout.addWidget(self.evalCurveCanvasTitle)

        self.evalCurveCanvasHint = QLabel(self.evalCurveCanvas)
        self.evalCurveCanvasHint.setObjectName(u"evalCurveCanvasHint")
        self.evalCurveCanvasHint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.evalCurveCanvasHint.setWordWrap(True)

        self.evalCurveCanvasLayout.addWidget(self.evalCurveCanvasHint)

        self.evalCurveCanvasBottomSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.evalCurveCanvasLayout.addItem(self.evalCurveCanvasBottomSpace)


        self.evalCurvesTabLayout.addWidget(self.evalCurveCanvas)

        self.evalCurvesTabLayout.setStretch(1, 1)

        self.evalChartsLayout.addWidget(self.evalCurvesTab)

        self.evalConfusionTab = QGroupBox(self.evalChartsPanel)
        self.evalConfusionTab.setObjectName(u"evalConfusionTab")
        self.evalConfusionTabLayout = QVBoxLayout(self.evalConfusionTab)
        self.evalConfusionTabLayout.setSpacing(6)
        self.evalConfusionTabLayout.setObjectName(u"evalConfusionTabLayout")
        self.evalNormalizeMatrixCheck = QCheckBox(self.evalConfusionTab)
        self.evalNormalizeMatrixCheck.setObjectName(u"evalNormalizeMatrixCheck")
        self.evalNormalizeMatrixCheck.setChecked(True)

        self.evalConfusionTabLayout.addWidget(self.evalNormalizeMatrixCheck)

        self.evalConfusionCanvas = QFrame(self.evalConfusionTab)
        self.evalConfusionCanvas.setObjectName(u"evalConfusionCanvas")
        self.evalConfusionCanvasLayout = QVBoxLayout(self.evalConfusionCanvas)
        self.evalConfusionCanvasLayout.setSpacing(12)
        self.evalConfusionCanvasLayout.setObjectName(u"evalConfusionCanvasLayout")
        self.evalConfusionCanvasTopSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.evalConfusionCanvasLayout.addItem(self.evalConfusionCanvasTopSpace)

        self.evalConfusionCanvasTitle = QLabel(self.evalConfusionCanvas)
        self.evalConfusionCanvasTitle.setObjectName(u"evalConfusionCanvasTitle")
        self.evalConfusionCanvasTitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.evalConfusionCanvasLayout.addWidget(self.evalConfusionCanvasTitle)

        self.evalConfusionCanvasHint = QLabel(self.evalConfusionCanvas)
        self.evalConfusionCanvasHint.setObjectName(u"evalConfusionCanvasHint")
        self.evalConfusionCanvasHint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.evalConfusionCanvasHint.setWordWrap(True)

        self.evalConfusionCanvasLayout.addWidget(self.evalConfusionCanvasHint)

        self.evalConfusionCanvasBottomSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.evalConfusionCanvasLayout.addItem(self.evalConfusionCanvasBottomSpace)


        self.evalConfusionTabLayout.addWidget(self.evalConfusionCanvas)

        self.evalConfusionTabLayout.setStretch(1, 1)

        self.evalChartsLayout.addWidget(self.evalConfusionTab)

        self.evalChartsLayout.setStretch(0, 1)
        self.evalChartsLayout.setStretch(1, 1)
        self.evalOverviewSplitter.addWidget(self.evalChartsPanel)
        self.evalPerformanceTab = QGroupBox(self.evalOverviewSplitter)
        self.evalPerformanceTab.setObjectName(u"evalPerformanceTab")
        self.evalPerformanceTabLayout = QVBoxLayout(self.evalPerformanceTab)
        self.evalPerformanceTabLayout.setSpacing(6)
        self.evalPerformanceTabLayout.setObjectName(u"evalPerformanceTabLayout")
        self.evalPerformanceTable = QTableWidget(self.evalPerformanceTab)
        if (self.evalPerformanceTable.columnCount() < 8):
            self.evalPerformanceTable.setColumnCount(8)
        __qtablewidgetitem9 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(0, __qtablewidgetitem9)
        __qtablewidgetitem10 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(1, __qtablewidgetitem10)
        __qtablewidgetitem11 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(2, __qtablewidgetitem11)
        __qtablewidgetitem12 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(3, __qtablewidgetitem12)
        __qtablewidgetitem13 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(4, __qtablewidgetitem13)
        __qtablewidgetitem14 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(5, __qtablewidgetitem14)
        __qtablewidgetitem15 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(6, __qtablewidgetitem15)
        __qtablewidgetitem16 = QTableWidgetItem()
        self.evalPerformanceTable.setHorizontalHeaderItem(7, __qtablewidgetitem16)
        self.evalPerformanceTable.setObjectName(u"evalPerformanceTable")
        self.evalPerformanceTable.setAlternatingRowColors(True)
        self.evalPerformanceTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.evalPerformanceTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.evalPerformanceTable.setRowCount(0)
        self.evalPerformanceTable.setColumnCount(8)
        self.evalPerformanceTable.horizontalHeader().setStretchLastSection(False)
        self.evalPerformanceTable.verticalHeader().setVisible(False)

        self.evalPerformanceTabLayout.addWidget(self.evalPerformanceTable)

        self.evalOverviewSplitter.addWidget(self.evalPerformanceTab)

        self.evalOverviewLayout.addWidget(self.evalOverviewSplitter)

        self.evalDashboardTabs.addTab(self.evalOverviewTab, "")
        self.evalConfigTab = QWidget()
        self.evalConfigTab.setObjectName(u"evalConfigTab")
        self.evalConfigTabLayout = QVBoxLayout(self.evalConfigTab)
        self.evalConfigTabLayout.setSpacing(12)
        self.evalConfigTabLayout.setObjectName(u"evalConfigTabLayout")
        self.evalConfigPreview = QPlainTextEdit(self.evalConfigTab)
        self.evalConfigPreview.setObjectName(u"evalConfigPreview")
        self.evalConfigPreview.setReadOnly(True)

        self.evalConfigTabLayout.addWidget(self.evalConfigPreview)

        self.evalDashboardTabs.addTab(self.evalConfigTab, "")
        self.evalConsoleTab = QWidget()
        self.evalConsoleTab.setObjectName(u"evalConsoleTab")
        self.evalConsoleTabLayout = QVBoxLayout(self.evalConsoleTab)
        self.evalConsoleTabLayout.setObjectName(u"evalConsoleTabLayout")
        self.evalConsoleGroup = QGroupBox(self.evalConsoleTab)
        self.evalConsoleGroup.setObjectName(u"evalConsoleGroup")
        self.evalConsoleGroupLayout = QVBoxLayout(self.evalConsoleGroup)
        self.evalConsoleGroupLayout.setSpacing(12)
        self.evalConsoleGroupLayout.setObjectName(u"evalConsoleGroupLayout")
        self.evalConsoleEdit = QPlainTextEdit(self.evalConsoleGroup)
        self.evalConsoleEdit.setObjectName(u"evalConsoleEdit")
        self.evalConsoleEdit.setReadOnly(True)

        self.evalConsoleGroupLayout.addWidget(self.evalConsoleEdit)


        self.evalConsoleTabLayout.addWidget(self.evalConsoleGroup)

        self.evalDashboardTabs.addTab(self.evalConsoleTab, "")

        self.evalDashboardLayout.addWidget(self.evalDashboardTabs)

        self.evalDashboardLayout.setStretch(3, 1)
        self.evalSplitter.addWidget(self.evalDashboard)

        self.evalTabLayout.addWidget(self.evalSplitter)

        self.workflowTabs.addTab(self.evalTab, "")
        self.predictTab = QWidget()
        self.predictTab.setObjectName(u"predictTab")
        self.predictTabLayout = QVBoxLayout(self.predictTab)
        self.predictTabLayout.setSpacing(12)
        self.predictTabLayout.setObjectName(u"predictTabLayout")
        self.predictSplitter = QSplitter(self.predictTab)
        self.predictSplitter.setObjectName(u"predictSplitter")
        self.predictSplitter.setOrientation(Qt.Orientation.Horizontal)
        self.predictSettingsScroll = QScrollArea(self.predictSplitter)
        self.predictSettingsScroll.setObjectName(u"predictSettingsScroll")
        self.predictSettingsScroll.setWidgetResizable(True)
        self.predictSettingsScroll.setMinimumSize(QSize(280, 0))
        self.predictSettingsScroll.setMaximumSize(QSize(330, 16777215))
        self.predictSettings = QWidget()
        self.predictSettings.setObjectName(u"predictSettings")
        self.predictSettingsLayout = QVBoxLayout(self.predictSettings)
        self.predictSettingsLayout.setSpacing(6)
        self.predictSettingsLayout.setObjectName(u"predictSettingsLayout")
        self.predictSettingsLayout.setContentsMargins(4, -1, 4, -1)
        self.predictModelGroup = QGroupBox(self.predictSettings)
        self.predictModelGroup.setObjectName(u"predictModelGroup")
        self.predictModelGroupLayout = QVBoxLayout(self.predictModelGroup)
        self.predictModelGroupLayout.setSpacing(12)
        self.predictModelGroupLayout.setObjectName(u"predictModelGroupLayout")
        self.predictWeightsEdit = QLineEdit(self.predictModelGroup)
        self.predictWeightsEdit.setObjectName(u"predictWeightsEdit")

        self.predictModelGroupLayout.addWidget(self.predictWeightsEdit)

        self.predictBrowseWeightsButton = QPushButton(self.predictModelGroup)
        self.predictBrowseWeightsButton.setObjectName(u"predictBrowseWeightsButton")
        self.predictBrowseWeightsButton.setMinimumSize(QSize(0, 36))

        self.predictModelGroupLayout.addWidget(self.predictBrowseWeightsButton)

        self.predictDataPathEdit = QLineEdit(self.predictModelGroup)
        self.predictDataPathEdit.setObjectName(u"predictDataPathEdit")
        self.predictDataPathEdit.setReadOnly(True)

        self.predictModelGroupLayout.addWidget(self.predictDataPathEdit)

        self.predictBrowseDataButton = QPushButton(self.predictModelGroup)
        self.predictBrowseDataButton.setObjectName(u"predictBrowseDataButton")
        self.predictBrowseDataButton.setMinimumSize(QSize(0, 36))

        self.predictModelGroupLayout.addWidget(self.predictBrowseDataButton)

        self.predictParametersForm = QFormLayout()
        self.predictParametersForm.setSpacing(6)
        self.predictParametersForm.setObjectName(u"predictParametersForm")
        self.predictBackboneComboLabel = QLabel(self.predictModelGroup)
        self.predictBackboneComboLabel.setObjectName(u"predictBackboneComboLabel")

        self.predictParametersForm.setWidget(0, QFormLayout.ItemRole.LabelRole, self.predictBackboneComboLabel)

        self.predictBackboneCombo = QComboBox(self.predictModelGroup)
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.addItem("")
        self.predictBackboneCombo.setObjectName(u"predictBackboneCombo")

        self.predictParametersForm.setWidget(0, QFormLayout.ItemRole.FieldRole, self.predictBackboneCombo)

        self.predictImageSizeSpinLabel = QLabel(self.predictModelGroup)
        self.predictImageSizeSpinLabel.setObjectName(u"predictImageSizeSpinLabel")

        self.predictParametersForm.setWidget(1, QFormLayout.ItemRole.LabelRole, self.predictImageSizeSpinLabel)

        self.predictImageSizeSpin = QSpinBox(self.predictModelGroup)
        self.predictImageSizeSpin.setObjectName(u"predictImageSizeSpin")
        self.predictImageSizeSpin.setMinimum(0)
        self.predictImageSizeSpin.setMaximum(10000)
        self.predictImageSizeSpin.setValue(544)

        self.predictParametersForm.setWidget(1, QFormLayout.ItemRole.FieldRole, self.predictImageSizeSpin)

        self.predictDeviceComboLabel = QLabel(self.predictModelGroup)
        self.predictDeviceComboLabel.setObjectName(u"predictDeviceComboLabel")

        self.predictParametersForm.setWidget(2, QFormLayout.ItemRole.LabelRole, self.predictDeviceComboLabel)

        self.predictDeviceCombo = QComboBox(self.predictModelGroup)
        self.predictDeviceCombo.addItem("")
        self.predictDeviceCombo.addItem("")
        self.predictDeviceCombo.setObjectName(u"predictDeviceCombo")

        self.predictParametersForm.setWidget(2, QFormLayout.ItemRole.FieldRole, self.predictDeviceCombo)

        self.predictConfSpinLabel = QLabel(self.predictModelGroup)
        self.predictConfSpinLabel.setObjectName(u"predictConfSpinLabel")

        self.predictParametersForm.setWidget(3, QFormLayout.ItemRole.LabelRole, self.predictConfSpinLabel)

        self.predictConfSpin = QDoubleSpinBox(self.predictModelGroup)
        self.predictConfSpin.setObjectName(u"predictConfSpin")
        self.predictConfSpin.setDecimals(4)
        self.predictConfSpin.setMaximum(1.000000000000000)
        self.predictConfSpin.setSingleStep(0.000100000000000)
        self.predictConfSpin.setValue(0.500000000000000)

        self.predictParametersForm.setWidget(3, QFormLayout.ItemRole.FieldRole, self.predictConfSpin)


        self.predictModelGroupLayout.addLayout(self.predictParametersForm)


        self.predictSettingsLayout.addWidget(self.predictModelGroup)

        self.predictFilesGroup = QGroupBox(self.predictSettings)
        self.predictFilesGroup.setObjectName(u"predictFilesGroup")
        self.predictFilesGroupLayout = QVBoxLayout(self.predictFilesGroup)
        self.predictFilesGroupLayout.setSpacing(12)
        self.predictFilesGroupLayout.setObjectName(u"predictFilesGroupLayout")
        self.predictFilesButtons = QHBoxLayout()
        self.predictFilesButtons.setSpacing(12)
        self.predictFilesButtons.setObjectName(u"predictFilesButtons")
        self.predictAddFilesButton = QPushButton(self.predictFilesGroup)
        self.predictAddFilesButton.setObjectName(u"predictAddFilesButton")
        self.predictAddFilesButton.setMinimumSize(QSize(0, 36))

        self.predictFilesButtons.addWidget(self.predictAddFilesButton)

        self.predictAddFolderButton = QPushButton(self.predictFilesGroup)
        self.predictAddFolderButton.setObjectName(u"predictAddFolderButton")
        self.predictAddFolderButton.setMinimumSize(QSize(0, 36))

        self.predictFilesButtons.addWidget(self.predictAddFolderButton)


        self.predictFilesGroupLayout.addLayout(self.predictFilesButtons)

        self.predictFilesList = QListWidget(self.predictFilesGroup)
        self.predictFilesList.setObjectName(u"predictFilesList")
        self.predictFilesList.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.predictFilesList.setMinimumSize(QSize(0, 170))

        self.predictFilesGroupLayout.addWidget(self.predictFilesList)

        self.predictFileCountLabel = QLabel(self.predictFilesGroup)
        self.predictFileCountLabel.setObjectName(u"predictFileCountLabel")

        self.predictFilesGroupLayout.addWidget(self.predictFileCountLabel)

        self.predictRemoveButtons = QHBoxLayout()
        self.predictRemoveButtons.setSpacing(12)
        self.predictRemoveButtons.setObjectName(u"predictRemoveButtons")
        self.predictRemoveFilesButton = QPushButton(self.predictFilesGroup)
        self.predictRemoveFilesButton.setObjectName(u"predictRemoveFilesButton")
        self.predictRemoveFilesButton.setMinimumSize(QSize(0, 36))

        self.predictRemoveButtons.addWidget(self.predictRemoveFilesButton)

        self.predictClearFilesButton = QPushButton(self.predictFilesGroup)
        self.predictClearFilesButton.setObjectName(u"predictClearFilesButton")
        self.predictClearFilesButton.setMinimumSize(QSize(0, 36))

        self.predictRemoveButtons.addWidget(self.predictClearFilesButton)


        self.predictFilesGroupLayout.addLayout(self.predictRemoveButtons)


        self.predictSettingsLayout.addWidget(self.predictFilesGroup)

        self.predictOutputGroup = QGroupBox(self.predictSettings)
        self.predictOutputGroup.setObjectName(u"predictOutputGroup")
        self.predictOutputGroupLayout = QVBoxLayout(self.predictOutputGroup)
        self.predictOutputGroupLayout.setSpacing(12)
        self.predictOutputGroupLayout.setObjectName(u"predictOutputGroupLayout")
        self.predictOutputRootEdit = QLineEdit(self.predictOutputGroup)
        self.predictOutputRootEdit.setObjectName(u"predictOutputRootEdit")

        self.predictOutputGroupLayout.addWidget(self.predictOutputRootEdit)

        self.predictOutputHint = QLabel(self.predictOutputGroup)
        self.predictOutputHint.setObjectName(u"predictOutputHint")
        self.predictOutputHint.setWordWrap(True)

        self.predictOutputGroupLayout.addWidget(self.predictOutputHint)

        self.predictOutputBrowseButton = QPushButton(self.predictOutputGroup)
        self.predictOutputBrowseButton.setObjectName(u"predictOutputBrowseButton")
        self.predictOutputBrowseButton.setMinimumSize(QSize(0, 36))

        self.predictOutputGroupLayout.addWidget(self.predictOutputBrowseButton)


        self.predictSettingsLayout.addWidget(self.predictOutputGroup)

        self.predictExportButton = QPushButton(self.predictSettings)
        self.predictExportButton.setObjectName(u"predictExportButton")
        self.predictExportButton.setMinimumSize(QSize(0, 36))

        self.predictSettingsLayout.addWidget(self.predictExportButton)

        self.predictControlsSpace = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.predictSettingsLayout.addItem(self.predictControlsSpace)

        self.predictSettingsScroll.setWidget(self.predictSettings)
        self.predictSplitter.addWidget(self.predictSettingsScroll)
        self.predictDashboard = QWidget(self.predictSplitter)
        self.predictDashboard.setObjectName(u"predictDashboard")
        self.predictDashboardLayout = QVBoxLayout(self.predictDashboard)
        self.predictDashboardLayout.setSpacing(8)
        self.predictDashboardLayout.setObjectName(u"predictDashboardLayout")
        self.predictDashboardLayout.setContentsMargins(0, 0, 0, 0)
        self.predictActionsLayout = QHBoxLayout()
        self.predictActionsLayout.setObjectName(u"predictActionsLayout")
        self.predictRunButton = QPushButton(self.predictDashboard)
        self.predictRunButton.setObjectName(u"predictRunButton")
        self.predictRunButton.setMinimumSize(QSize(0, 36))

        self.predictActionsLayout.addWidget(self.predictRunButton)

        self.predictStopButton = QPushButton(self.predictDashboard)
        self.predictStopButton.setObjectName(u"predictStopButton")
        self.predictStopButton.setMinimumSize(QSize(0, 36))
        self.predictStopButton.setEnabled(False)

        self.predictActionsLayout.addWidget(self.predictStopButton)


        self.predictDashboardLayout.addLayout(self.predictActionsLayout)

        self.predictMetricsLayout = QHBoxLayout()
        self.predictMetricsLayout.setSpacing(12)
        self.predictMetricsLayout.setObjectName(u"predictMetricsLayout")
        self.predictProcessedCard = QFrame(self.predictDashboard)
        self.predictProcessedCard.setObjectName(u"predictProcessedCard")
        self.predictProcessedCardLayout = QVBoxLayout(self.predictProcessedCard)
        self.predictProcessedCardLayout.setSpacing(4)
        self.predictProcessedCardLayout.setObjectName(u"predictProcessedCardLayout")
        self.predictProcessedCardLayout.setContentsMargins(8, 8, 8, 8)
        self.predictProcessedCardTitle = QLabel(self.predictProcessedCard)
        self.predictProcessedCardTitle.setObjectName(u"predictProcessedCardTitle")

        self.predictProcessedCardLayout.addWidget(self.predictProcessedCardTitle)

        self.predictProcessedCardValue = QLabel(self.predictProcessedCard)
        self.predictProcessedCardValue.setObjectName(u"predictProcessedCardValue")

        self.predictProcessedCardLayout.addWidget(self.predictProcessedCardValue)


        self.predictMetricsLayout.addWidget(self.predictProcessedCard)

        self.predictTotalCard = QFrame(self.predictDashboard)
        self.predictTotalCard.setObjectName(u"predictTotalCard")
        self.predictTotalCardLayout = QVBoxLayout(self.predictTotalCard)
        self.predictTotalCardLayout.setSpacing(4)
        self.predictTotalCardLayout.setObjectName(u"predictTotalCardLayout")
        self.predictTotalCardLayout.setContentsMargins(8, 8, 8, 8)
        self.predictTotalCardTitle = QLabel(self.predictTotalCard)
        self.predictTotalCardTitle.setObjectName(u"predictTotalCardTitle")

        self.predictTotalCardLayout.addWidget(self.predictTotalCardTitle)

        self.predictTotalCardValue = QLabel(self.predictTotalCard)
        self.predictTotalCardValue.setObjectName(u"predictTotalCardValue")

        self.predictTotalCardLayout.addWidget(self.predictTotalCardValue)


        self.predictMetricsLayout.addWidget(self.predictTotalCard)

        self.predictClassesCard = QFrame(self.predictDashboard)
        self.predictClassesCard.setObjectName(u"predictClassesCard")
        self.predictClassesCardLayout = QVBoxLayout(self.predictClassesCard)
        self.predictClassesCardLayout.setSpacing(4)
        self.predictClassesCardLayout.setObjectName(u"predictClassesCardLayout")
        self.predictClassesCardLayout.setContentsMargins(8, 8, 8, 8)
        self.predictClassesCardTitle = QLabel(self.predictClassesCard)
        self.predictClassesCardTitle.setObjectName(u"predictClassesCardTitle")

        self.predictClassesCardLayout.addWidget(self.predictClassesCardTitle)

        self.predictClassesCardValue = QLabel(self.predictClassesCard)
        self.predictClassesCardValue.setObjectName(u"predictClassesCardValue")

        self.predictClassesCardLayout.addWidget(self.predictClassesCardValue)


        self.predictMetricsLayout.addWidget(self.predictClassesCard)

        self.predictLatencyCard = QFrame(self.predictDashboard)
        self.predictLatencyCard.setObjectName(u"predictLatencyCard")
        self.predictLatencyCardLayout = QVBoxLayout(self.predictLatencyCard)
        self.predictLatencyCardLayout.setSpacing(4)
        self.predictLatencyCardLayout.setObjectName(u"predictLatencyCardLayout")
        self.predictLatencyCardLayout.setContentsMargins(8, 8, 8, 8)
        self.predictLatencyCardTitle = QLabel(self.predictLatencyCard)
        self.predictLatencyCardTitle.setObjectName(u"predictLatencyCardTitle")

        self.predictLatencyCardLayout.addWidget(self.predictLatencyCardTitle)

        self.predictLatencyCardValue = QLabel(self.predictLatencyCard)
        self.predictLatencyCardValue.setObjectName(u"predictLatencyCardValue")

        self.predictLatencyCardLayout.addWidget(self.predictLatencyCardValue)


        self.predictMetricsLayout.addWidget(self.predictLatencyCard)


        self.predictDashboardLayout.addLayout(self.predictMetricsLayout)

        self.predictProgressBar = QProgressBar(self.predictDashboard)
        self.predictProgressBar.setObjectName(u"predictProgressBar")
        self.predictProgressBar.setValue(0)

        self.predictDashboardLayout.addWidget(self.predictProgressBar)

        self.predictResultsTabs = QTabWidget(self.predictDashboard)
        self.predictResultsTabs.setObjectName(u"predictResultsTabs")
        self.predictPreviewTab = QWidget()
        self.predictPreviewTab.setObjectName(u"predictPreviewTab")
        self.predictPreviewLayout = QVBoxLayout(self.predictPreviewTab)
        self.predictPreviewLayout.setObjectName(u"predictPreviewLayout")
        self.predictViewerToolbar = QHBoxLayout()
        self.predictViewerToolbar.setSpacing(12)
        self.predictViewerToolbar.setObjectName(u"predictViewerToolbar")
        self.predictPreviousButton = QPushButton(self.predictPreviewTab)
        self.predictPreviousButton.setObjectName(u"predictPreviousButton")
        self.predictPreviousButton.setMinimumSize(QSize(0, 36))

        self.predictViewerToolbar.addWidget(self.predictPreviousButton)

        self.predictCurrentFileLabel = QLabel(self.predictPreviewTab)
        self.predictCurrentFileLabel.setObjectName(u"predictCurrentFileLabel")

        self.predictViewerToolbar.addWidget(self.predictCurrentFileLabel)

        self.predictPositionLabel = QLabel(self.predictPreviewTab)
        self.predictPositionLabel.setObjectName(u"predictPositionLabel")

        self.predictViewerToolbar.addWidget(self.predictPositionLabel)

        self.predictNextButton = QPushButton(self.predictPreviewTab)
        self.predictNextButton.setObjectName(u"predictNextButton")
        self.predictNextButton.setMinimumSize(QSize(0, 36))

        self.predictViewerToolbar.addWidget(self.predictNextButton)

        self.predictViewModeCombo = QComboBox(self.predictPreviewTab)
        self.predictViewModeCombo.addItem("")
        self.predictViewModeCombo.addItem("")
        self.predictViewModeCombo.setObjectName(u"predictViewModeCombo")

        self.predictViewerToolbar.addWidget(self.predictViewModeCombo)

        self.predictFitButton = QPushButton(self.predictPreviewTab)
        self.predictFitButton.setObjectName(u"predictFitButton")
        self.predictFitButton.setMinimumSize(QSize(0, 36))

        self.predictViewerToolbar.addWidget(self.predictFitButton)


        self.predictPreviewLayout.addLayout(self.predictViewerToolbar)

        self.predictImageViewer = QLabel(self.predictPreviewTab)
        self.predictImageViewer.setObjectName(u"predictImageViewer")
        self.predictImageViewer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.predictImageViewer.setMinimumSize(QSize(0, 120))

        self.predictPreviewLayout.addWidget(self.predictImageViewer)

        self.predictPreviewLayout.setStretch(1, 1)
        self.predictResultsTabs.addTab(self.predictPreviewTab, "")
        self.predictImageResultsTab = QWidget()
        self.predictImageResultsTab.setObjectName(u"predictImageResultsTab")
        self.predictImageResultsTabLayout = QVBoxLayout(self.predictImageResultsTab)
        self.predictImageResultsTabLayout.setSpacing(12)
        self.predictImageResultsTabLayout.setObjectName(u"predictImageResultsTabLayout")
        self.predictDetectionsTable = QTableWidget(self.predictImageResultsTab)
        if (self.predictDetectionsTable.columnCount() < 7):
            self.predictDetectionsTable.setColumnCount(7)
        __qtablewidgetitem17 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(0, __qtablewidgetitem17)
        __qtablewidgetitem18 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(1, __qtablewidgetitem18)
        __qtablewidgetitem19 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(2, __qtablewidgetitem19)
        __qtablewidgetitem20 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(3, __qtablewidgetitem20)
        __qtablewidgetitem21 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(4, __qtablewidgetitem21)
        __qtablewidgetitem22 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(5, __qtablewidgetitem22)
        __qtablewidgetitem23 = QTableWidgetItem()
        self.predictDetectionsTable.setHorizontalHeaderItem(6, __qtablewidgetitem23)
        self.predictDetectionsTable.setObjectName(u"predictDetectionsTable")
        self.predictDetectionsTable.setAlternatingRowColors(True)
        self.predictDetectionsTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.predictDetectionsTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.predictDetectionsTable.setRowCount(0)
        self.predictDetectionsTable.setColumnCount(7)
        self.predictDetectionsTable.horizontalHeader().setStretchLastSection(True)
        self.predictDetectionsTable.verticalHeader().setVisible(False)

        self.predictImageResultsTabLayout.addWidget(self.predictDetectionsTable)

        self.predictCoordinatesLabel = QLabel(self.predictImageResultsTab)
        self.predictCoordinatesLabel.setObjectName(u"predictCoordinatesLabel")

        self.predictImageResultsTabLayout.addWidget(self.predictCoordinatesLabel)

        self.predictResultsTabs.addTab(self.predictImageResultsTab, "")
        self.predictTotalsTab = QWidget()
        self.predictTotalsTab.setObjectName(u"predictTotalsTab")
        self.predictTotalsTabLayout = QVBoxLayout(self.predictTotalsTab)
        self.predictTotalsTabLayout.setSpacing(12)
        self.predictTotalsTabLayout.setObjectName(u"predictTotalsTabLayout")
        self.predictClassTotalsTable = QTableWidget(self.predictTotalsTab)
        if (self.predictClassTotalsTable.columnCount() < 4):
            self.predictClassTotalsTable.setColumnCount(4)
        __qtablewidgetitem24 = QTableWidgetItem()
        self.predictClassTotalsTable.setHorizontalHeaderItem(0, __qtablewidgetitem24)
        __qtablewidgetitem25 = QTableWidgetItem()
        self.predictClassTotalsTable.setHorizontalHeaderItem(1, __qtablewidgetitem25)
        __qtablewidgetitem26 = QTableWidgetItem()
        self.predictClassTotalsTable.setHorizontalHeaderItem(2, __qtablewidgetitem26)
        __qtablewidgetitem27 = QTableWidgetItem()
        self.predictClassTotalsTable.setHorizontalHeaderItem(3, __qtablewidgetitem27)
        self.predictClassTotalsTable.setObjectName(u"predictClassTotalsTable")
        self.predictClassTotalsTable.setAlternatingRowColors(True)
        self.predictClassTotalsTable.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.predictClassTotalsTable.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.predictClassTotalsTable.setRowCount(0)
        self.predictClassTotalsTable.setColumnCount(4)
        self.predictClassTotalsTable.horizontalHeader().setStretchLastSection(True)
        self.predictClassTotalsTable.verticalHeader().setVisible(False)

        self.predictTotalsTabLayout.addWidget(self.predictClassTotalsTable)

        self.predictTotalsHint = QLabel(self.predictTotalsTab)
        self.predictTotalsHint.setObjectName(u"predictTotalsHint")

        self.predictTotalsTabLayout.addWidget(self.predictTotalsHint)

        self.predictResultsTabs.addTab(self.predictTotalsTab, "")
        self.predictConsoleTab = QWidget()
        self.predictConsoleTab.setObjectName(u"predictConsoleTab")
        self.predictConsoleTabLayout = QVBoxLayout(self.predictConsoleTab)
        self.predictConsoleTabLayout.setSpacing(12)
        self.predictConsoleTabLayout.setObjectName(u"predictConsoleTabLayout")
        self.predictConsoleEdit = QPlainTextEdit(self.predictConsoleTab)
        self.predictConsoleEdit.setObjectName(u"predictConsoleEdit")
        self.predictConsoleEdit.setReadOnly(True)

        self.predictConsoleTabLayout.addWidget(self.predictConsoleEdit)

        self.predictResultsTabs.addTab(self.predictConsoleTab, "")

        self.predictDashboardLayout.addWidget(self.predictResultsTabs)

        self.predictDashboardLayout.setStretch(3, 1)
        self.predictSplitter.addWidget(self.predictDashboard)

        self.predictTabLayout.addWidget(self.predictSplitter)

        self.workflowTabs.addTab(self.predictTab, "")

        self.mainLayout.addWidget(self.workflowTabs)

        self.mainLayout.setStretch(2, 1)
        MainWindow.setCentralWidget(self.centralWidget)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.retranslateUi(MainWindow)

        self.workflowTabs.setCurrentIndex(0)
        self.predictResultsTabs.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"RT-DETR Studio", None))
        MainWindow.setStyleSheet(QCoreApplication.translate("MainWindow", u"QWidget { font-family: \"Segoe UI\", \"Malgun Gothic\"; font-size: 13px; color: #d9dbe0; background-color: #151619; }\n"
"QMainWindow, QWidget#centralWidget { background-color: #0d0e10; }\n"
"QLabel { background: transparent; }\n"
"QLabel#appTitle { font-size: 20px; font-weight: 700; color: #f0f1f4; }\n"
"QLabel#subtitleLabel { color: #9296a0; font-size: 11px; }\n"
"QLabel#globalStatusLabel { color: #65d99b; }\n"
"QGroupBox { background: #191a1e; border: 1px solid #303238; border-radius: 7px; margin-top: 16px; padding: 10px 3px 3px; font-weight: 600; }\n"
"QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; color: #aeb2bd; }\n"
"QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox { background: #101114; border: 1px solid #36383f; border-radius: 5px; padding: 4px 6px; min-height: 18px; selection-background-color: #246644; selection-color: #ffffff; }\n"
"QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus { border-color: #58c78c; }\n"
"QLineEdit:disabled, QComboBox:disabled, QS"
                        "pinBox:disabled, QDoubleSpinBox:disabled { color: #757985; border-color: #2c2e34; background: #18191d; }\n"
"QComboBox::drop-down { border: none; width: 22px; }\n"
"QComboBox QAbstractItemView { background: #202126; color: #e0e2e8; border: 1px solid #444751; selection-background-color: #254c36; selection-color: #ffffff; padding: 4px; }\n"
"QPushButton { background: #24262b; color: #d9dbe0; border: 1px solid #3a3d45; border-radius: 5px; padding: 7px 12px; font-weight: 500; }\n"
"QPushButton:hover { background: #30333a; border-color: #656a77; }\n"
"QPushButton:pressed { background: #1a1c21; }\n"
"QPushButton:focus { border-color: #6ddd9e; }\n"
"QPushButton:disabled { color: #777c88; background: #202126; border-color: #303238; }\n"
"QPushButton#trainRunButton, QPushButton#evalRunButton, QPushButton#predictRunButton { background: #58cf8e; color: #091b10; border: 1px solid #58cf8e; font-weight: 700; }\n"
"QPushButton#trainRunButton:hover, QPushButton#evalRunButton:hover, QPushButton#predictRunButton:hover { backgro"
                        "und: #7bdfa6; border-color: #7bdfa6; }\n"
"QPushButton#trainRunButton:pressed, QPushButton#evalRunButton:pressed, QPushButton#predictRunButton:pressed { background: #37ac6c; }\n"
"QPushButton#trainRunButton:disabled, QPushButton#evalRunButton:disabled, QPushButton#predictRunButton:disabled { background: #24272b; color: #858a94; border-color: #383c43; }\n"
"QTabWidget::pane { border: 1px solid #303238; background: #151619; border-radius: 6px; }\n"
"QTabBar::tab { background: #0d0e10; color: #a0a4af; padding: 8px 18px; border-bottom: 2px solid transparent; }\n"
"QTabBar::tab:hover { background: #222429; color: #e6e8ed; }\n"
"QTabBar::tab:selected { background: #202226; color: #7de2a8; border-bottom: 2px solid #58cf8e; font-weight: 600; }\n"
"QTableWidget, QListWidget { background: #131417; border: 1px solid #303238; border-radius: 4px; alternate-background-color: #1d1f24; gridline-color: #303238; selection-background-color: #244b39; selection-color: #f0faf3; }\n"
"QTableWidget::item, QListWidget::item { padding:"
                        " 5px; }\n"
"QHeaderView::section { background: #24262c; color: #b5b9c3; border: none; border-bottom: 1px solid #363942; padding: 8px; font-weight: 600; }\n"
"QTableCornerButton::section { background: #24262c; border: none; }\n"
"QScrollArea { border: none; background: transparent; }\n"
"QPlainTextEdit { background: #0d0e10; color: #c2c5ce; border: 1px solid #303238; border-radius: 5px; font-family: Consolas, monospace; padding: 8px; selection-background-color: #28563a; }\n"
"QProgressBar { background: #202227; color: #eef0f4; border: 1px solid #383b44; border-radius: 4px; min-height: 18px; text-align: center; }\n"
"QProgressBar::chunk { background: #317453; border-radius: 3px; }\n"
"QCheckBox { background: transparent; spacing: 7px; }\n"
"QCheckBox::indicator { width: 14px; height: 14px; border: 1px solid #616672; border-radius: 3px; background: #141519; }\n"
"QCheckBox::indicator:checked { background: #58cf8e; border: 3px solid #204e32; }\n"
"QCheckBox::indicator:disabled { background: #303238; border-color: "
                        "#474b55; }\n"
"QSplitter::handle { background: #30333b; width: 3px; }\n"
"QScrollBar:vertical { background: #151619; width: 10px; margin: 0; }\n"
"QScrollBar:horizontal { background: #151619; height: 10px; margin: 0; }\n"
"QScrollBar::handle { background: #444853; border-radius: 4px; min-height: 25px; min-width: 25px; }\n"
"QScrollBar::handle:hover { background: #737987; }\n"
"QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }\n"
"QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }\n"
"QStatusBar { background: #0d0e10; color: #969ba7; border-top: 1px solid #2c2f36; }\n"
"QStatusBar::item { border: none; }\n"
"QToolTip { background: #272a31; color: #e9ebf0; border: 1px solid #737987; padding: 6px; }\n"
"QFrame#trainEpochCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#trainEpochCardTitle { color: #9a9fac; }\n"
"QLabel#trainEpochCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#trainLossCard { background: #1b1d2"
                        "2; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#trainLossCardTitle { color: #9a9fac; }\n"
"QLabel#trainLossCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#trainMapCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#trainMapCardTitle { color: #9a9fac; }\n"
"QLabel#trainMapCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#trainEtaCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#trainEtaCardTitle { color: #9a9fac; }\n"
"QLabel#trainEtaCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#trainLossChart { background: #131519; border: 1px solid #2f323a; border-radius: 7px; }\n"
"QLabel#trainLossChartTitle { color: #c6cad4; font-size: 16px; font-weight: 600; }\n"
"QLabel#trainLossChartHint { color: #9a9fac; }\n"
"QFrame#trainMetricsChart { background: #131519; border: 1px solid #2f323a; border-radius: 7px; }\n"
"QLabel#trainMetricsChartTitle { color: #c"
                        "6cad4; font-size: 16px; font-weight: 600; }\n"
"QLabel#trainMetricsChartHint { color: #9a9fac; }\n"
"QLabel#evalThresholdHint { color: #9a9fac; }\n"
"QFrame#evalMapCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#evalMapCardTitle { color: #9a9fac; }\n"
"QLabel#evalMapCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#evalPrecisionCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#evalPrecisionCardTitle { color: #9a9fac; }\n"
"QLabel#evalPrecisionCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#evalRecallCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#evalRecallCardTitle { color: #9a9fac; }\n"
"QLabel#evalRecallCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#evalF1Card { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#evalF1CardTitle { color: #9a9fac; }\n"
"QLabel#evalF1CardValue { colo"
                        "r: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#evalCurveCanvas { background: #131519; border: 1px solid #2f323a; border-radius: 7px; }\n"
"QLabel#evalCurveCanvasTitle { color: #c6cad4; font-size: 16px; font-weight: 600; }\n"
"QLabel#evalCurveCanvasHint { color: #9a9fac; }\n"
"QFrame#evalConfusionCanvas { background: #131519; border: 1px solid #2f323a; border-radius: 7px; }\n"
"QLabel#evalConfusionCanvasTitle { color: #c6cad4; font-size: 16px; font-weight: 600; }\n"
"QLabel#evalConfusionCanvasHint { color: #9a9fac; }\n"
"QFrame#predictProcessedCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#predictProcessedCardTitle { color: #9a9fac; }\n"
"QLabel#predictProcessedCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#predictTotalCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#predictTotalCardTitle { color: #9a9fac; }\n"
"QLabel#predictTotalCardValue { color: #eceef3; font-size: 25px; font-weight: 600"
                        "; }\n"
"QFrame#predictClassesCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#predictClassesCardTitle { color: #9a9fac; }\n"
"QLabel#predictClassesCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#predictLatencyCard { background: #1b1d22; border: 1px solid #343740; border-radius: 7px; }\n"
"QLabel#predictLatencyCardTitle { color: #9a9fac; }\n"
"QLabel#predictLatencyCardValue { color: #eceef3; font-size: 25px; font-weight: 600; }\n"
"QFrame#predictImageViewer { background: #131519; border: 1px solid #2f323a; border-radius: 7px; }\n"
"QLabel#predictTotalsHint { color: #9a9fac; }\n"
"\n"
"QFrame#statusHud { background: #17181c; border: 1px solid #32353e; border-radius: 9px; }\n"
"QFrame#hudDatasetCard, QFrame#hudTrainWeightsCard, QFrame#hudEvalWeightsCard, QFrame#hudExecutionCard { background: #202227; border: none; border-left: 2px solid #414650; border-radius: 4px; }\n"
"QLabel#hudDatasetTitle, QLabel#hudTrainWeightsTitle, QLabel#hudEvalWeightsTit"
                        "le, QLabel#hudExecutionTitle { color: #9ca2af; font-size: 11px; font-weight: 600; }\n"
"QLabel#hudDatasetValue, QLabel#hudTrainWeightsValue, QLabel#hudEvalWeightsValue, QLabel#globalStatusLabel { font-size: 17px; font-weight: 600; color: #e4e7ed; }\n"
"QLabel[tone=\"ready\"] { color: #6ed7a0; }\n"
"QLabel[tone=\"warning\"] { color: #e5b86a; }\n"
"QLabel[tone=\"error\"] { color: #ed8585; }\n"
"QLabel[tone=\"active\"] { color: #73c8e8; }\n"
"QLabel[tone=\"neutral\"] { color: #c0c5d0; }\n"
"QGroupBox#datasetGroup { margin-top: 10px; padding: 8px 3px 2px; }\n"
"QPushButton#trainStopButton, QPushButton#evalStopButton { color: #e69a92; }\n"
"QPushButton#trainStopButton:disabled, QPushButton#evalStopButton:disabled { color: #777c88; }\n"
"\n"
"QLabel#hudDatasetValue[tone=\"ready\"], QLabel#hudTrainWeightsValue[tone=\"ready\"], QLabel#hudEvalWeightsValue[tone=\"ready\"], QLabel#globalStatusLabel[tone=\"ready\"] { color: #6ed7a0; }\n"
"QLabel#hudDatasetValue[tone=\"warning\"], QLabel#hudTrainWeightsValue[tone=\"warning"
                        "\"], QLabel#hudEvalWeightsValue[tone=\"warning\"], QLabel#globalStatusLabel[tone=\"warning\"] { color: #e5b86a; }\n"
"QLabel#hudDatasetValue[tone=\"error\"], QLabel#hudTrainWeightsValue[tone=\"error\"], QLabel#hudEvalWeightsValue[tone=\"error\"], QLabel#globalStatusLabel[tone=\"error\"] { color: #ed8585; }\n"
"QLabel#hudDatasetValue[tone=\"active\"], QLabel#hudTrainWeightsValue[tone=\"active\"], QLabel#hudEvalWeightsValue[tone=\"active\"], QLabel#globalStatusLabel[tone=\"active\"] { color: #73c8e8; }\n"
"QLabel#hudDatasetValue[tone=\"neutral\"], QLabel#hudTrainWeightsValue[tone=\"neutral\"], QLabel#hudEvalWeightsValue[tone=\"neutral\"], QLabel#globalStatusLabel[tone=\"neutral\"] { color: #c0c5d0; }", None))
        self.appTitle.setText(QCoreApplication.translate("MainWindow", u"RT-DETR Studio", None))
        self.subtitleLabel.setText(QCoreApplication.translate("MainWindow", u"TRAINING WORKSPACE", None))
        self.hudDatasetTitle.setText(QCoreApplication.translate("MainWindow", u"DATASET", None))
        self.hudDatasetValue.setText(QCoreApplication.translate("MainWindow", u"Not selected", None))
        self.hudTrainWeightsTitle.setText(QCoreApplication.translate("MainWindow", u"TRAIN WEIGHTS", None))
        self.hudTrainWeightsValue.setText(QCoreApplication.translate("MainWindow", u"From scratch", None))
        self.hudEvalWeightsTitle.setText(QCoreApplication.translate("MainWindow", u"EVAL WEIGHTS", None))
        self.hudEvalWeightsValue.setText(QCoreApplication.translate("MainWindow", u"Not selected", None))
        self.hudExecutionTitle.setText(QCoreApplication.translate("MainWindow", u"EXECUTION", None))
        self.globalStatusLabel.setText(QCoreApplication.translate("MainWindow", u"\u25cf  \ub300\uae30 \uc911", None))
        self.datasetGroup.setTitle(QCoreApplication.translate("MainWindow", u"\uacf5\ud1b5 \ub370\uc774\ud130\uc14b \u00b7 Train / Eval \uacf5\uc720", None))
        self.datasetPathEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ub370\uc774\ud130\uc14b \ub8e8\ud2b8 \ud3f4\ub354\ub97c \uc120\ud0dd\ud558\uc138\uc694", None))
        self.browseDatasetButton.setText(QCoreApplication.translate("MainWindow", u"\ud3f4\ub354 \uc120\ud0dd", None))
        self.rescanDatasetButton.setText(QCoreApplication.translate("MainWindow", u"Split \ub2e4\uc2dc \ucc3e\uae30", None))
        self.datasetSplitStatusLabel.setText(QCoreApplication.translate("MainWindow", u"Train \u2014    Val \u2014    Test \u2014", None))
        self.datasetClassesLabel.setText(QCoreApplication.translate("MainWindow", u"\ud074\ub798\uc2a4 \u2014", None))
        self.datasetAnnotationStatusLabel.setText(QCoreApplication.translate("MainWindow", u"\uc774\ubbf8\uc9c0 / annotation \uacbd\ub85c \ud655\uc778 \ub300\uae30", None))
        self.trainModelGroup.setTitle(QCoreApplication.translate("MainWindow", u"\ubaa8\ub378", None))
        self.trainBackboneComboLabel.setText(QCoreApplication.translate("MainWindow", u"Backbone", None))
        self.trainBackboneCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"hgnetv2_b0", None))
        self.trainBackboneCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"hgnetv2_b1", None))
        self.trainBackboneCombo.setItemText(2, QCoreApplication.translate("MainWindow", u"hgnetv2_b2", None))
        self.trainBackboneCombo.setItemText(3, QCoreApplication.translate("MainWindow", u"hgnetv2_b3", None))
        self.trainBackboneCombo.setItemText(4, QCoreApplication.translate("MainWindow", u"hgnetv2_b4", None))
        self.trainBackboneCombo.setItemText(5, QCoreApplication.translate("MainWindow", u"hgnetv2_b5", None))
        self.trainBackboneCombo.setItemText(6, QCoreApplication.translate("MainWindow", u"hgnetv2_b6", None))
        self.trainBackboneCombo.setItemText(7, QCoreApplication.translate("MainWindow", u"presnet18", None))
        self.trainBackboneCombo.setItemText(8, QCoreApplication.translate("MainWindow", u"presnet34", None))
        self.trainBackboneCombo.setItemText(9, QCoreApplication.translate("MainWindow", u"presnet50", None))
        self.trainBackboneCombo.setItemText(10, QCoreApplication.translate("MainWindow", u"presnet101", None))
        self.trainBackboneCombo.setItemText(11, QCoreApplication.translate("MainWindow", u"cspresnet_s", None))
        self.trainBackboneCombo.setItemText(12, QCoreApplication.translate("MainWindow", u"cspresnet_m", None))
        self.trainBackboneCombo.setItemText(13, QCoreApplication.translate("MainWindow", u"cspresnet_l", None))
        self.trainBackboneCombo.setItemText(14, QCoreApplication.translate("MainWindow", u"cspresnet_x", None))
        self.trainBackboneCombo.setItemText(15, QCoreApplication.translate("MainWindow", u"cspdarknet", None))

        self.trainTeacherComboLabel.setText(QCoreApplication.translate("MainWindow", u"Teacher", None))
        self.trainTeacherCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"dinov3_vitb16", None))

        self.trainWeightModeComboLabel.setText(QCoreApplication.translate("MainWindow", u"\ucd08\uae30\ud654", None))
        self.trainWeightModeCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"\ucc98\uc74c\ubd80\ud130 \ud559\uc2b5", None))
        self.trainWeightModeCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"\uae30\ubcf8 \uac00\uc911\uce58 \ub2e4\uc6b4\ub85c\ub4dc", None))
        self.trainWeightModeCombo.setItemText(2, QCoreApplication.translate("MainWindow", u"\uccb4\ud06c\ud3ec\uc778\ud2b8\uc5d0\uc11c \uc7ac\uac1c", None))
        self.trainWeightModeCombo.setItemText(3, QCoreApplication.translate("MainWindow", u"Fine-tune from checkpoint", None))

#if QT_CONFIG(tooltip)
        self.trainWeightModeCombo.setToolTip(QCoreApplication.translate("MainWindow", u"Fine-tune: start a new run using compatible model weights. Resume: restore the same training model, epoch and optimizer.", None))
#endif // QT_CONFIG(tooltip)
        self.trainWeightsEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\uac00\uc911\uce58 / resume \uccb4\ud06c\ud3ec\uc778\ud2b8 \uacbd\ub85c", None))
        self.trainBrowseWeightsButton.setText(QCoreApplication.translate("MainWindow", u"\uac00\uc911\uce58 \uc120\ud0dd", None))
        self.trainParametersGroup.setTitle(QCoreApplication.translate("MainWindow", u"\ud559\uc2b5 \ud30c\ub77c\ubbf8\ud130", None))
        self.trainEpochsSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Epochs", None))
        self.trainBatchSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Batch", None))
        self.trainWorkersSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Workers", None))
        self.trainImageSizeSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Image size", None))
        self.trainSeedSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Seed", None))
        self.trainDeviceComboLabel.setText(QCoreApplication.translate("MainWindow", u"Device", None))
        self.trainDeviceCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"cuda:0", None))
        self.trainDeviceCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"cpu", None))

        self.trainOptimizerComboLabel.setText(QCoreApplication.translate("MainWindow", u"Optimizer", None))
        self.trainOptimizerCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"AdamW", None))

        self.trainLrSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Learning rate", None))
        self.trainBackboneLrSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Backbone LR", None))
        self.trainWeightDecaySpinLabel.setText(QCoreApplication.translate("MainWindow", u"Weight decay", None))
        self.trainSchedulerComboLabel.setText(QCoreApplication.translate("MainWindow", u"Scheduler", None))
        self.trainSchedulerCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"cosine", None))

        self.trainWarmupSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Warmup steps", None))
        self.trainAmpCheck.setText(QCoreApplication.translate("MainWindow", u"AMP", None))
        self.trainEmaCheck.setText(QCoreApplication.translate("MainWindow", u"EMA", None))
        self.trainAugmentationCheck.setText(QCoreApplication.translate("MainWindow", u"Augmentation", None))
        self.trainAdvancedButton.setText(QCoreApplication.translate("MainWindow", u"\uc99d\uac15 \u00b7 \uace0\uae09 \uc124\uc815\u2026", None))
        self.trainOutputGroup.setTitle(QCoreApplication.translate("MainWindow", u"Output root (all tasks)", None))
        self.trainRunNameEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\uc2e4\ud589 \uc774\ub984 \u00b7 \ube44\uc6b0\uba74 \uc790\ub3d9 \uc0dd\uc131", None))
        self.trainOutputRootEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Output root (shared by Train / Eval / Predict)", None))
        self.trainOutputHint.setText(QCoreApplication.translate("MainWindow", u"runs/train/<run>\n"
"logs/train/<run>", None))
        self.trainOutputBrowseButton.setText(QCoreApplication.translate("MainWindow", u"Select output root", None))
        self.trainRunButton.setText(QCoreApplication.translate("MainWindow", u"\u25b6  Run training", None))
        self.trainStopButton.setText(QCoreApplication.translate("MainWindow", u"\uc911\uc9c0", None))
        self.trainEpochCardTitle.setText(QCoreApplication.translate("MainWindow", u"EPOCH", None))
        self.trainEpochCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.trainLossCardTitle.setText(QCoreApplication.translate("MainWindow", u"TRAIN LOSS", None))
        self.trainLossCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.trainMapCardTitle.setText(QCoreApplication.translate("MainWindow", u"VAL mAP 50\u201395", None))
        self.trainMapCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.trainEtaCardTitle.setText(QCoreApplication.translate("MainWindow", u"\ub0a8\uc740 \uc2dc\uac04", None))
        self.trainEtaCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.trainProgressBar.setFormat(QCoreApplication.translate("MainWindow", u"\ud559\uc2b5 \ub300\uae30", None))
        self.trainLossChartTitle.setText(QCoreApplication.translate("MainWindow", u"Training & validation loss", None))
        self.trainLossChartHint.setText(QCoreApplication.translate("MainWindow", u"epoch\ubcc4 mal \u00b7 bbox \u00b7 giou \ucd94\uc774\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4", None))
        self.trainMetricsChartTitle.setText(QCoreApplication.translate("MainWindow", u"Validation metrics", None))
        self.trainMetricsChartHint.setText(QCoreApplication.translate("MainWindow", u"mAP \u00b7 Precision \u00b7 Recall \ucd94\uc774\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4", None))
        self.trainDashboardTabs.setTabText(self.trainDashboardTabs.indexOf(self.trainChartsTab), QCoreApplication.translate("MainWindow", u"Loss / Metrics", None))
        ___qtablewidgetitem = self.trainHistoryTable.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"Epoch", None))
        ___qtablewidgetitem1 = self.trainHistoryTable.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"mal", None))
        ___qtablewidgetitem2 = self.trainHistoryTable.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindow", u"bbox", None))
        ___qtablewidgetitem3 = self.trainHistoryTable.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindow", u"giou", None))
        ___qtablewidgetitem4 = self.trainHistoryTable.horizontalHeaderItem(4)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("MainWindow", u"Val loss", None))
        ___qtablewidgetitem5 = self.trainHistoryTable.horizontalHeaderItem(5)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("MainWindow", u"mAP 50\u201395", None))
        ___qtablewidgetitem6 = self.trainHistoryTable.horizontalHeaderItem(6)
        ___qtablewidgetitem6.setText(QCoreApplication.translate("MainWindow", u"Precision", None))
        ___qtablewidgetitem7 = self.trainHistoryTable.horizontalHeaderItem(7)
        ___qtablewidgetitem7.setText(QCoreApplication.translate("MainWindow", u"Recall", None))
        ___qtablewidgetitem8 = self.trainHistoryTable.horizontalHeaderItem(8)
        ___qtablewidgetitem8.setText(QCoreApplication.translate("MainWindow", u"LR", None))
        self.trainDashboardTabs.setTabText(self.trainDashboardTabs.indexOf(self.trainHistoryTab), QCoreApplication.translate("MainWindow", u"Epoch \uae30\ub85d", None))
        self.trainConfigPreview.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\uc2e4\ud589 \uc2dc \ud655\uc815\ub41c \uc124\uc815\uc774 \ud45c\uc2dc\ub429\ub2c8\ub2e4.", None))
        self.trainDashboardTabs.setTabText(self.trainDashboardTabs.indexOf(self.trainConfigTab), QCoreApplication.translate("MainWindow", u"\uc2e4\ud589 \uc124\uc815", None))
        self.trainConsoleGroup.setTitle(QCoreApplication.translate("MainWindow", u"Run console", None))
        self.trainConsoleEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud559\uc2b5\uc744 \uc2dc\uc791\ud558\uba74 \uc2e4\ud589 \ub85c\uadf8\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4.", None))
        self.trainDashboardTabs.setTabText(self.trainDashboardTabs.indexOf(self.trainConsoleTab), QCoreApplication.translate("MainWindow", u"Console", None))
        self.workflowTabs.setTabText(self.workflowTabs.indexOf(self.trainTab), QCoreApplication.translate("MainWindow", u"Train", None))
        self.evalModelGroup.setTitle(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00 \ubaa8\ub378", None))
        self.evalWeightsEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud559\uc2b5\ub41c \uccb4\ud06c\ud3ec\uc778\ud2b8 \uacbd\ub85c", None))
        self.evalBrowseWeightsButton.setText(QCoreApplication.translate("MainWindow", u"\uccb4\ud06c\ud3ec\uc778\ud2b8 \uc120\ud0dd", None))
        self.evalBackboneComboLabel.setText(QCoreApplication.translate("MainWindow", u"Backbone", None))
        self.evalBackboneCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"hgnetv2_b0", None))
        self.evalBackboneCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"hgnetv2_b1", None))
        self.evalBackboneCombo.setItemText(2, QCoreApplication.translate("MainWindow", u"hgnetv2_b2", None))
        self.evalBackboneCombo.setItemText(3, QCoreApplication.translate("MainWindow", u"hgnetv2_b3", None))
        self.evalBackboneCombo.setItemText(4, QCoreApplication.translate("MainWindow", u"hgnetv2_b4", None))
        self.evalBackboneCombo.setItemText(5, QCoreApplication.translate("MainWindow", u"hgnetv2_b5", None))
        self.evalBackboneCombo.setItemText(6, QCoreApplication.translate("MainWindow", u"hgnetv2_b6", None))
        self.evalBackboneCombo.setItemText(7, QCoreApplication.translate("MainWindow", u"presnet18", None))
        self.evalBackboneCombo.setItemText(8, QCoreApplication.translate("MainWindow", u"presnet34", None))
        self.evalBackboneCombo.setItemText(9, QCoreApplication.translate("MainWindow", u"presnet50", None))
        self.evalBackboneCombo.setItemText(10, QCoreApplication.translate("MainWindow", u"presnet101", None))
        self.evalBackboneCombo.setItemText(11, QCoreApplication.translate("MainWindow", u"cspresnet_s", None))
        self.evalBackboneCombo.setItemText(12, QCoreApplication.translate("MainWindow", u"cspresnet_m", None))
        self.evalBackboneCombo.setItemText(13, QCoreApplication.translate("MainWindow", u"cspresnet_l", None))
        self.evalBackboneCombo.setItemText(14, QCoreApplication.translate("MainWindow", u"cspresnet_x", None))
        self.evalBackboneCombo.setItemText(15, QCoreApplication.translate("MainWindow", u"cspdarknet", None))

        self.evalParametersGroup.setTitle(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00 \ud30c\ub77c\ubbf8\ud130", None))
        self.evalSplitComboLabel.setText(QCoreApplication.translate("MainWindow", u"Dataset split", None))
        self.evalSplitCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"\ub370\uc774\ud130\uc14b \uc120\ud0dd \ud6c4 \ud45c\uc2dc", None))

        self.evalBatchSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Batch", None))
        self.evalWorkersSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Workers", None))
        self.evalImageSizeSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Image size", None))
        self.evalSeedSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Seed", None))
        self.evalDeviceComboLabel.setText(QCoreApplication.translate("MainWindow", u"Device", None))
        self.evalDeviceCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"cuda:0", None))
        self.evalDeviceCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"cpu", None))

        self.evalConfSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Conf threshold", None))
        self.evalIouSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Match IoU", None))
        self.evalThresholdHint.setText(QCoreApplication.translate("MainWindow", u"Conf / IoU\ub294 \uace0\uc815 \uc784\uacc4\uac12 P\u00b7R \ubc0f confusion matrix \uae30\uc900\uc785\ub2c8\ub2e4.", None))
        self.evalOutputGroup.setTitle(QCoreApplication.translate("MainWindow", u"Output root (all tasks)", None))
        self.evalRunNameEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\uc2e4\ud589 \uc774\ub984 \u00b7 \ube44\uc6b0\uba74 \uc790\ub3d9 \uc0dd\uc131", None))
        self.evalOutputRootEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Output root (shared by Train / Eval / Predict)", None))
        self.evalOutputHint.setText(QCoreApplication.translate("MainWindow", u"runs/eval/<run>\n"
"logs/eval/<run>", None))
        self.evalOutputBrowseButton.setText(QCoreApplication.translate("MainWindow", u"Select output root", None))
        self.evalExportButton.setText(QCoreApplication.translate("MainWindow", u"\uc131\ub2a5\ud45c / \uadf8\ub798\ud504 \ub0b4\ubcf4\ub0b4\uae30", None))
        self.evalRunButton.setText(QCoreApplication.translate("MainWindow", u"\u25b6  Run evaluation", None))
        self.evalStopButton.setText(QCoreApplication.translate("MainWindow", u"\uc911\uc9c0", None))
        self.evalMapCardTitle.setText(QCoreApplication.translate("MainWindow", u"mAP 50\u201395", None))
        self.evalMapCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.evalPrecisionCardTitle.setText(QCoreApplication.translate("MainWindow", u"PRECISION", None))
        self.evalPrecisionCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.evalRecallCardTitle.setText(QCoreApplication.translate("MainWindow", u"RECALL", None))
        self.evalRecallCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.evalF1CardTitle.setText(QCoreApplication.translate("MainWindow", u"F1", None))
        self.evalF1CardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.evalProgressBar.setFormat(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00 \ub300\uae30", None))
        self.evalCurvesTab.setTitle(QCoreApplication.translate("MainWindow", u"Curves", None))
        self.evalCurveTypeCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"PR curve", None))
        self.evalCurveTypeCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"Precision\u2013Confidence", None))
        self.evalCurveTypeCombo.setItemText(2, QCoreApplication.translate("MainWindow", u"Recall\u2013Confidence", None))
        self.evalCurveTypeCombo.setItemText(3, QCoreApplication.translate("MainWindow", u"F1\u2013Confidence", None))

        self.evalCurveClassCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"\uc804\uccb4 \ud074\ub798\uc2a4", None))

        self.evalCurveCanvasTitle.setText(QCoreApplication.translate("MainWindow", u"Evaluation curves", None))
        self.evalCurveCanvasHint.setText(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00 \uc644\ub8cc \ud6c4 \ud074\ub798\uc2a4\ubcc4 \uace1\uc120\uc774 \ud45c\uc2dc\ub429\ub2c8\ub2e4", None))
        self.evalConfusionTab.setTitle(QCoreApplication.translate("MainWindow", u"Confusion matrix", None))
        self.evalNormalizeMatrixCheck.setText(QCoreApplication.translate("MainWindow", u"\uc815\uaddc\ud654\ud574\uc11c \ud45c\uc2dc", None))
        self.evalConfusionCanvasTitle.setText(QCoreApplication.translate("MainWindow", u"Confusion matrix", None))
        self.evalConfusionCanvasHint.setText(QCoreApplication.translate("MainWindow", u"\ud589: \uc2e4\uc81c \ud074\ub798\uc2a4 \u00b7 \uc5f4: \uc608\uce21 \ud074\ub798\uc2a4 \u00b7 background \ud3ec\ud568", None))
        self.evalPerformanceTab.setTitle(QCoreApplication.translate("MainWindow", u"Class performance", None))
        ___qtablewidgetitem9 = self.evalPerformanceTable.horizontalHeaderItem(0)
        ___qtablewidgetitem9.setText(QCoreApplication.translate("MainWindow", u"Class", None))
        ___qtablewidgetitem10 = self.evalPerformanceTable.horizontalHeaderItem(1)
        ___qtablewidgetitem10.setText(QCoreApplication.translate("MainWindow", u"Images", None))
        ___qtablewidgetitem11 = self.evalPerformanceTable.horizontalHeaderItem(2)
        ___qtablewidgetitem11.setText(QCoreApplication.translate("MainWindow", u"Instances", None))
        ___qtablewidgetitem12 = self.evalPerformanceTable.horizontalHeaderItem(3)
        ___qtablewidgetitem12.setText(QCoreApplication.translate("MainWindow", u"Precision", None))
        ___qtablewidgetitem13 = self.evalPerformanceTable.horizontalHeaderItem(4)
        ___qtablewidgetitem13.setText(QCoreApplication.translate("MainWindow", u"Recall", None))
        ___qtablewidgetitem14 = self.evalPerformanceTable.horizontalHeaderItem(5)
        ___qtablewidgetitem14.setText(QCoreApplication.translate("MainWindow", u"F1", None))
        ___qtablewidgetitem15 = self.evalPerformanceTable.horizontalHeaderItem(6)
        ___qtablewidgetitem15.setText(QCoreApplication.translate("MainWindow", u"AP50", None))
        ___qtablewidgetitem16 = self.evalPerformanceTable.horizontalHeaderItem(7)
        ___qtablewidgetitem16.setText(QCoreApplication.translate("MainWindow", u"AP50\u201395", None))
        self.evalDashboardTabs.setTabText(self.evalDashboardTabs.indexOf(self.evalOverviewTab), QCoreApplication.translate("MainWindow", u"Overview", None))
        self.evalConfigPreview.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00\uc5d0 \uc0ac\uc6a9\ud55c \uc124\uc815\uc774 \ud45c\uc2dc\ub429\ub2c8\ub2e4.", None))
        self.evalDashboardTabs.setTabText(self.evalDashboardTabs.indexOf(self.evalConfigTab), QCoreApplication.translate("MainWindow", u"\uc2e4\ud589 \uc124\uc815", None))
        self.evalConsoleGroup.setTitle(QCoreApplication.translate("MainWindow", u"Evaluation console", None))
        self.evalConsoleEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud3c9\uac00\ub97c \uc2dc\uc791\ud558\uba74 \uc2e4\ud589 \ub85c\uadf8\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4.", None))
        self.evalDashboardTabs.setTabText(self.evalDashboardTabs.indexOf(self.evalConsoleTab), QCoreApplication.translate("MainWindow", u"Console", None))
        self.workflowTabs.setTabText(self.workflowTabs.indexOf(self.evalTab), QCoreApplication.translate("MainWindow", u"Eval", None))
        self.predictModelGroup.setTitle(QCoreApplication.translate("MainWindow", u"\ucd94\ub860 \ubaa8\ub378", None))
        self.predictWeightsEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud559\uc2b5\ub41c \uccb4\ud06c\ud3ec\uc778\ud2b8 \uacbd\ub85c", None))
        self.predictBrowseWeightsButton.setText(QCoreApplication.translate("MainWindow", u"\uccb4\ud06c\ud3ec\uc778\ud2b8 \uc120\ud0dd", None))
        self.predictDataPathEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\ud074\ub798\uc2a4 \uc815\ubcf4 YAML (data.yaml)", None))
        self.predictBrowseDataButton.setText(QCoreApplication.translate("MainWindow", u"\ud074\ub798\uc2a4 YAML \uc120\ud0dd", None))
        self.predictBackboneComboLabel.setText(QCoreApplication.translate("MainWindow", u"Backbone", None))
        self.predictBackboneCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"hgnetv2_b0", None))
        self.predictBackboneCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"hgnetv2_b1", None))
        self.predictBackboneCombo.setItemText(2, QCoreApplication.translate("MainWindow", u"hgnetv2_b2", None))
        self.predictBackboneCombo.setItemText(3, QCoreApplication.translate("MainWindow", u"hgnetv2_b3", None))
        self.predictBackboneCombo.setItemText(4, QCoreApplication.translate("MainWindow", u"hgnetv2_b4", None))
        self.predictBackboneCombo.setItemText(5, QCoreApplication.translate("MainWindow", u"hgnetv2_b5", None))
        self.predictBackboneCombo.setItemText(6, QCoreApplication.translate("MainWindow", u"hgnetv2_b6", None))
        self.predictBackboneCombo.setItemText(7, QCoreApplication.translate("MainWindow", u"presnet18", None))
        self.predictBackboneCombo.setItemText(8, QCoreApplication.translate("MainWindow", u"presnet34", None))
        self.predictBackboneCombo.setItemText(9, QCoreApplication.translate("MainWindow", u"presnet50", None))
        self.predictBackboneCombo.setItemText(10, QCoreApplication.translate("MainWindow", u"presnet101", None))
        self.predictBackboneCombo.setItemText(11, QCoreApplication.translate("MainWindow", u"cspresnet_s", None))
        self.predictBackboneCombo.setItemText(12, QCoreApplication.translate("MainWindow", u"cspresnet_m", None))
        self.predictBackboneCombo.setItemText(13, QCoreApplication.translate("MainWindow", u"cspresnet_l", None))
        self.predictBackboneCombo.setItemText(14, QCoreApplication.translate("MainWindow", u"cspresnet_x", None))
        self.predictBackboneCombo.setItemText(15, QCoreApplication.translate("MainWindow", u"cspdarknet", None))

        self.predictImageSizeSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Image size", None))
        self.predictDeviceComboLabel.setText(QCoreApplication.translate("MainWindow", u"Device", None))
        self.predictDeviceCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"cuda:0", None))
        self.predictDeviceCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"cpu", None))

        self.predictConfSpinLabel.setText(QCoreApplication.translate("MainWindow", u"Conf threshold", None))
        self.predictFilesGroup.setTitle(QCoreApplication.translate("MainWindow", u"\uc785\ub825 \uc774\ubbf8\uc9c0", None))
        self.predictAddFilesButton.setText(QCoreApplication.translate("MainWindow", u"\ud30c\uc77c \ucd94\uac00", None))
        self.predictAddFolderButton.setText(QCoreApplication.translate("MainWindow", u"\ud3f4\ub354 \ucd94\uac00", None))
        self.predictFileCountLabel.setText(QCoreApplication.translate("MainWindow", u"\uc120\ud0dd\ud55c \uc774\ubbf8\uc9c0 0\uac1c", None))
        self.predictRemoveFilesButton.setText(QCoreApplication.translate("MainWindow", u"\uc120\ud0dd \uc81c\uac70", None))
        self.predictClearFilesButton.setText(QCoreApplication.translate("MainWindow", u"\uc804\uccb4 \ube44\uc6b0\uae30", None))
        self.predictOutputGroup.setTitle(QCoreApplication.translate("MainWindow", u"Output root (all tasks)", None))
        self.predictOutputRootEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Output root (shared by Train / Eval / Predict)", None))
        self.predictOutputHint.setText(QCoreApplication.translate("MainWindow", u"runs/predict/<run>\n"
"logs/predict/<run>", None))
        self.predictOutputBrowseButton.setText(QCoreApplication.translate("MainWindow", u"Select output root", None))
        self.predictExportButton.setText(QCoreApplication.translate("MainWindow", u"Overlay / \uacb0\uacfc \uc800\uc7a5", None))
        self.predictRunButton.setText(QCoreApplication.translate("MainWindow", u"\u25b6  Predict all", None))
        self.predictStopButton.setText(QCoreApplication.translate("MainWindow", u"\uc911\uc9c0", None))
        self.predictProcessedCardTitle.setText(QCoreApplication.translate("MainWindow", u"\ucc98\ub9ac \uc774\ubbf8\uc9c0 / \uc804\uccb4", None))
        self.predictProcessedCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.predictTotalCardTitle.setText(QCoreApplication.translate("MainWindow", u"\uc804\uccb4 \uac80\ucd9c \uac1d\uccb4", None))
        self.predictTotalCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.predictClassesCardTitle.setText(QCoreApplication.translate("MainWindow", u"\uac80\ucd9c \ud074\ub798\uc2a4 \uc218", None))
        self.predictClassesCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.predictLatencyCardTitle.setText(QCoreApplication.translate("MainWindow", u"\ud3c9\uade0 \ucd94\ub860 \uc2dc\uac04", None))
        self.predictLatencyCardValue.setText(QCoreApplication.translate("MainWindow", u"\u2014", None))
        self.predictProgressBar.setFormat(QCoreApplication.translate("MainWindow", u"\ucd94\ub860 \ub300\uae30", None))
        self.predictPreviousButton.setText(QCoreApplication.translate("MainWindow", u"\u25c0  \uc774\uc804", None))
        self.predictCurrentFileLabel.setText(QCoreApplication.translate("MainWindow", u"\uc774\ubbf8\uc9c0\ub97c \ucd94\uac00\ud558\uc138\uc694", None))
        self.predictPositionLabel.setText(QCoreApplication.translate("MainWindow", u"0 / 0", None))
        self.predictNextButton.setText(QCoreApplication.translate("MainWindow", u"\ub2e4\uc74c  \u25b6", None))
        self.predictViewModeCombo.setItemText(0, QCoreApplication.translate("MainWindow", u"Overlay", None))
        self.predictViewModeCombo.setItemText(1, QCoreApplication.translate("MainWindow", u"\uc6d0\ubcf8", None))

        self.predictFitButton.setText(QCoreApplication.translate("MainWindow", u"\ud654\uba74 \ub9de\ucda4", None))
        self.predictImageViewer.setText(QCoreApplication.translate("MainWindow", u"\uc774\ubbf8\uc9c0 / Overlay \ubbf8\ub9ac\ubcf4\uae30\n"
"\n"
"\uc67c\ucabd\uc5d0\uc11c \ud30c\uc77c\uc744 \uc120\ud0dd\ud558\uc138\uc694", None))
        self.predictResultsTabs.setTabText(self.predictResultsTabs.indexOf(self.predictPreviewTab), QCoreApplication.translate("MainWindow", u"Preview", None))
        ___qtablewidgetitem17 = self.predictDetectionsTable.horizontalHeaderItem(0)
        ___qtablewidgetitem17.setText(QCoreApplication.translate("MainWindow", u"Class ID", None))
        ___qtablewidgetitem18 = self.predictDetectionsTable.horizontalHeaderItem(1)
        ___qtablewidgetitem18.setText(QCoreApplication.translate("MainWindow", u"Label", None))
        ___qtablewidgetitem19 = self.predictDetectionsTable.horizontalHeaderItem(2)
        ___qtablewidgetitem19.setText(QCoreApplication.translate("MainWindow", u"Confidence", None))
        ___qtablewidgetitem20 = self.predictDetectionsTable.horizontalHeaderItem(3)
        ___qtablewidgetitem20.setText(QCoreApplication.translate("MainWindow", u"x1", None))
        ___qtablewidgetitem21 = self.predictDetectionsTable.horizontalHeaderItem(4)
        ___qtablewidgetitem21.setText(QCoreApplication.translate("MainWindow", u"y1", None))
        ___qtablewidgetitem22 = self.predictDetectionsTable.horizontalHeaderItem(5)
        ___qtablewidgetitem22.setText(QCoreApplication.translate("MainWindow", u"x2", None))
        ___qtablewidgetitem23 = self.predictDetectionsTable.horizontalHeaderItem(6)
        ___qtablewidgetitem23.setText(QCoreApplication.translate("MainWindow", u"y2", None))
        self.predictCoordinatesLabel.setText(QCoreApplication.translate("MainWindow", u"\ubc15\uc2a4 \uc88c\ud45c: xyxyn (\uc815\uaddc\ud654 \uc88c\ud45c)", None))
        self.predictResultsTabs.setTabText(self.predictResultsTabs.indexOf(self.predictImageResultsTab), QCoreApplication.translate("MainWindow", u"\ud604\uc7ac \uc774\ubbf8\uc9c0", None))
        ___qtablewidgetitem24 = self.predictClassTotalsTable.horizontalHeaderItem(0)
        ___qtablewidgetitem24.setText(QCoreApplication.translate("MainWindow", u"Class ID", None))
        ___qtablewidgetitem25 = self.predictClassTotalsTable.horizontalHeaderItem(1)
        ___qtablewidgetitem25.setText(QCoreApplication.translate("MainWindow", u"Label", None))
        ___qtablewidgetitem26 = self.predictClassTotalsTable.horizontalHeaderItem(2)
        ___qtablewidgetitem26.setText(QCoreApplication.translate("MainWindow", u"\uac80\ucd9c \uac1d\uccb4 \uc218", None))
        ___qtablewidgetitem27 = self.predictClassTotalsTable.horizontalHeaderItem(3)
        ___qtablewidgetitem27.setText(QCoreApplication.translate("MainWindow", u"\uac80\ucd9c\ub41c \uc774\ubbf8\uc9c0 \uc218", None))
        self.predictTotalsHint.setText(QCoreApplication.translate("MainWindow", u"\uc804\uccb4 \uac80\ucd9c \uac1d\uccb4 \uc218\ub294 \uc120\ud0dd\ud55c \ubaa8\ub4e0 \uc774\ubbf8\uc9c0\uc758 confidence \uae30\uc900 \ud1b5\uacfc \uacb0\uacfc\uc785\ub2c8\ub2e4.", None))
        self.predictResultsTabs.setTabText(self.predictResultsTabs.indexOf(self.predictTotalsTab), QCoreApplication.translate("MainWindow", u"\uc804\uccb4 \ud074\ub798\uc2a4 \uc9d1\uacc4", None))
        self.predictConsoleEdit.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\uc774\ubbf8\uc9c0\ubcc4 \ucc98\ub9ac \uacb0\uacfc\uc640 \uc624\ub958\uac00 \ud45c\uc2dc\ub429\ub2c8\ub2e4.", None))
        self.predictResultsTabs.setTabText(self.predictResultsTabs.indexOf(self.predictConsoleTab), QCoreApplication.translate("MainWindow", u"Console", None))
        self.workflowTabs.setTabText(self.workflowTabs.indexOf(self.predictTab), QCoreApplication.translate("MainWindow", u"Predict", None))
    # retranslateUi

