# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QBoxLayout, QComboBox, QSizePolicy, QWidget

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from ...types.interface.application import iShell
from ...types.interface.services import iDeviceManager

# ==================================================================================
from .__playbackBase import PlaybackBase


# ==================================================================================
@workflow("InitializeUI")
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

    def deactivate(self):
        trace(f"{self.Name} deactivation not implemented yet" )
    
    def activate(self):        
        trace(f"{self.Name} activated")
        mainWindow: iShell = self.mainwindow
        deviceManager: iDeviceManager = mainWindow.services.deviceManager
        cboDevices: QComboBox = self._cboDevices
        currentKey: str = cboDevices.currentData()

        trace("Devices: ")

        cboDevices.blockSignals(True)
        try:
            cboDevices.clear()

            for key, value in deviceManager.devices.items():
                cboDevices.addItem(value.name, userData=key)

            index = cboDevices.findData(currentKey)
            cboDevices.setCurrentIndex(index if index >= 0 else 0)

        finally:
            cboDevices.blockSignals(False)
    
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

    