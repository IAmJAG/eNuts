# ====================================================================================================
import os

# ====================================================================================================
from asyncio import Task
from asyncio import sleep as asyncSleep
from asyncio import to_thread as toThread
from types import FunctionType
from typing import Callable, Optional

# ====================================================================================================
from PySide6.QtCore import QSettings, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QRadioButton,
)
from rich import inspect

# ====================================================================================================
from jAGFx.logging import error, trace
from jAGFx.workflow import workflowMethod
from jAGQt.widgets.commandBar import CommandBarButton
from jAGQt.widgets.page import Page
from utilities.page import newRow
from utilities.types.qt import ICONTYPE, LAYOUTDIRECTION, POLICY

# ====================================================================================================
from .__eNutsPageBase import ENUTSPageBase
from .utility import (
    PATH_DATASET,
    SET_MODEL_KEY,
    getDatasetCombo,
    getGenerateButton,
    getModels,
)


# ====================================================================================================
class DSBuilder(ENUTSPageBase):
    onGenClicked: Signal = Signal(QPushButton, QRadioButton, QComboBox)
    def __init__(
        self, title: str, description: str = "", icon: ICONTYPE | None = None,
        commandBarOn: bool = False, id: str | None = None, *args, **kwargs,        
    ) -> None:
        trace("ENTER")
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,  
        )
        self._models: dict[QRadioButton, FunctionType] = dict[
            QRadioButton, FunctionType
        ]()
        self._generateTask: Optional[Task] = None
        trace("EXIT")

    def activate(self):        
        settings: QSettings = self.mainwindow.settings
        model: str = settings.value(SET_MODEL_KEY, "CLASSIFIER")
        rad: QRadioButton
        for rad in self._models.keys():
            key: str = rad.text().strip().upper() 
            rad.setChecked(key==model)

    # ================================================================================================
    @workflowMethod
    def initializeUI(self) -> None:
        super().initializeUI()
        self.Layout.setDirection(QBoxLayout.Direction.TopToBottom)        
        self.Layout.setContentsMargins(8, 8, 8, 4)
        self.Layout.setSpacing(4)
        
        grpModel: QGroupBox = newRow(QGroupBox, "Models")
        layModel: QBoxLayout = grpModel.layout()
        layModel.setSpacing(16)
        
        models: dict = getModels(self)        
        for rad in models.keys(): layModel.addWidget(rad)
        layModel.addStretch()

        grpModel.setLayout(layModel)  # ==============================================================

        frmDataset: QFrame = newRow(QFrame)
        layDataset: QBoxLayout = frmDataset.layout()

        cboDataset: QComboBox = getDatasetCombo()
        lblDataset: QLabel = QLabel("Dataset: ")

        layDataset.addWidget(lblDataset)
        layDataset.addWidget(cboDataset)
        layDataset.addStretch()
        
        frmDataset.setLayout(layDataset)  # ==========================================================
        
        frmProgress: QFrame = newRow(QFrame, vPolicy=POLICY.Expanding, direction=LAYOUTDIRECTION.TopToBottom)
        frmProgress.setFixedHeight(16777215)        
        layProgress = frmProgress.layout()        

        logActivity: QPlainTextEdit = QPlainTextEdit("test")
        logActivity.setEnabled(False)
        
        progressBar: QProgressBar = QProgressBar()
        progressBar.setRange(0, 100)
        progressBar.setValue(0)

        layProgress.addWidget(logActivity, 1)
        layProgress.addWidget(progressBar)

        frmProgress.setLayout(layProgress)  # ========================================================

        self.addWidget(grpModel)
        self.addWidget(frmDataset)
        self.addWidget(frmProgress)
        self.addSpacer()

        btnGenerate: CommandBarButton = getGenerateButton(models, cboDataset, logActivity)                
        self.addCommand(btnGenerate, "base")
        self.addCommandStretch()

        self._models: dict = models