# ==================================================================================
from __future__ import annotations

# ==================================================================================
import os

# ==================================================================================
from pathlib import Path
from typing import Optional, Union

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QLabel,
    QPushButton,
    QSizePolicy,
)

# ==================================================================================
from jAGFx.workflow import workflowMethod
from jAGQt.types.interface.widgets.commandBar import iCommandBarButton, iCommandBarGroup
from jAGQt.widgets.commandBar import CommandBarButton, CommandBarGroup

# ==================================================================================
from .__playbackBase import PlaybackBase

# ==================================================================================
ICON_TYPE: type = Union[QIcon, QPixmap, str]
KEY_DATASET: str = "DATASET"
KEY_MODELS: str = "MODELS"
CON_EXTENTIONS: str = [".png", ".jpg", ".jpeg", ".bmp", ".webp"]
INI_DATASET_FOLDER: str = "assets/dataset/classifier/"
INI_MODEL_FOLDER: str = "assets/models/"
ROW_HEIGHTS: int = 30
# ==================================================================================

# ==================================================================================
class Training(PlaybackBase):
    def __init__(
        self, title: str, description: str = "",
        icon: Optional[ICON_TYPE] = None, commandBarOn: bool = False,
        id: Optional[str] = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

        self._currentModel: str = None
        self._currentDS: str = None

    @workflowMethod
    def InitializeUI(self) -> None:        
        super().InitializeUI()
        trace(f"[pages] Training page id={self.Id!r}")
        self.Layout.setSpacing(8)
        self.Layout.setContentsMargins(8, 16, 8, 16)
        
        extensions = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}        
        dsDirectory: Path = Path(INI_DATASET_FOLDER)
        modDirectory: Path = Path(INI_MODEL_FOLDER)
        os.makedirs(dsDirectory, exist_ok=True)
        os.makedirs(modDirectory, exist_ok=True)

        lblDataset: QLabel = QLabel("Dataset: ")
        cboDataset: QComboBox = QComboBox()
        for path in dsDirectory.iterdir():                        
            cboDataset.addItem(path.name, str(path))       

        dsLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)        
        dsLayout.setContentsMargins(0, 0, 0, 0)
        dsLayout.setSpacing(5)

        dsLayout.addWidget(lblDataset)
        dsLayout.addWidget(cboDataset)
        dsLayout.addStretch()

        dsFrame: QFrame = QFrame()
        dsFrame.setFixedHeight(ROW_HEIGHTS)
        dsFrame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        dsFrame.setLayout(dsLayout)
        # dsFrame.setStyleSheet("background-color: cyan;")        

        lblModel: QLabel = QLabel("Model: ")
        cboModel: QComboBox = QComboBox()
        cboModel.addItem("<New>", "<new>")
        for path in modDirectory.iterdir():                        
            cboModel.addItem(path.name, str(path))

        modLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        modLayout.setContentsMargins(0, 0, 0, 0)
        modLayout.setSpacing(5)

        modLayout.addWidget(lblModel)
        modLayout.addWidget(cboModel)
        modLayout.addStretch()

        modFrame: QFrame = QFrame()
        modFrame.setFixedHeight(ROW_HEIGHTS)
        modFrame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        modFrame.setLayout(modLayout)

        grp: iCommandBarGroup = CommandBarGroup("basic")
        btnTrain: iCommandBarButton | QPushButton = CommandBarButton("Train")
        btnTrain.clicked.connect(self._train)

        self.addCommand(btnTrain, group=grp)
        self.addCommandStretch()

        self.addWidget(dsFrame)
        self.addWidget(modFrame)
        self.addSpacer()
        
    def _train(self):
        trace("Train...")