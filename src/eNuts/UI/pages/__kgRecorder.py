# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QBoxLayout, QComboBox, QSizePolicy, QWidget

# ==================================================================================
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from .__playbackBase import PlaybackBase


# ==================================================================================
@workflow
class KGRecorder(PlaybackBase):
    def __init__(
        self, title: str, description: str,
        icon: QIcon | QPixmap | str | None = None,
        commandBarOn: bool = True, id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,  # noqa: B026
        )

        self._setDeviceTask: Task | None = None    

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        expandingPolicy: QSizePolicy.Policy = QSizePolicy.Policy.Expanding

        self.Layout.setDirection(QBoxLayout.Direction.LeftToRight)
        
        cboDevices: QComboBox = QComboBox(placeholderText="[select device]")

        sideLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        sideLayout.setContentsMargins(0, 0, 0, 0)        
        sideLayout.setSpacing(0)

        sideLayout.addWidget(cboDevices)
        sideLayout.addStretch()
        
        sideWidget: QWidget = QWidget()            
        sideWidget.setSizePolicy(QSizePolicy.Policy.Fixed, expandingPolicy)
        sideWidget.setFixedWidth(250)
        sideWidget.setLayout(sideLayout)
        
        self.addWidget(sideWidget)

        self._cboDevices: QComboBox = cboDevices
