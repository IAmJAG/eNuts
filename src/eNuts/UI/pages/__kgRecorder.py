# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from threading import Lock

# ==================================================================================
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QImage, QPixmap
from PySide6.QtWidgets import QBoxLayout, QComboBox, QSizePolicy, QWidget

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from fluxCore.types.interface.device import iDevice, iSCRCPY
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from ...types.interface.application import iShell
from ...types.interface.services import iDeviceManager, iStreamer

# ==================================================================================
from .__playbackBase import PlaybackBase

# ==================================================================================
_CFG_PERSIST_DEVICE: str = "KG_DEVICE"
# ==================================================================================


# ==================================================================================
@workflow("InitializeUI")
class KGRecorder(PlaybackBase):
    # No-arg notification: payload lives in the latest-frame mailbox.
    frameReady: Signal = Signal()

    def __init__(
        self, title: str, description: str,
        icon: QIcon | QPixmap | str | None = None,
        commandBarOn: bool = True, id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title, description, icon, commandBarOn, id, *args, **kwargs
        )
        self._deviceChangingTask: Task | None = None
        self._currentStreamer: iStreamer | None = None
        self._latestFrame: QImage | None = None
        self._frameMailboxLock: Lock = Lock()

    @property
    def settings(self):
        mainWindow: iShell = self.mainwindow
        return mainWindow.settings

    @property
    def mainwindow(self) -> iShell:
        return super().mainwindow

    @property
    def deviceManager(self) -> iDeviceManager:
        return self.mainwindow.services.deviceManager

    def deactivate(self):
        verbose(f"{self.Name} deactivation not implemented yet")
        self.deviceManager.unbind(self)

        streamer: iStreamer | None = self._currentStreamer
        if streamer is not None:
            streamer.unbind(self)
            self._currentStreamer = None

        with self._frameMailboxLock:
            self._latestFrame = None

    def activate(self):
        verbose(f"{self.Name} activated")
        self.deviceManager.bind(
            self, {
                "DEVICE_LIST_INITIALIZED": self._onDevicesInitialized
            }
        )

    def _onDevicesInitialized(self, devices: list[iDevice]):
        cboDevices: QComboBox = self._cboDevices
        currentData: str = cboDevices.currentData()
        currentKey: str = currentData if currentData else self.settings.value(_CFG_PERSIST_DEVICE, None)
        trace(f"Devices List Initialized count={len(devices)} : -> selected: {currentKey}")
        cboDevices.blockSignals(True)
        try:
            if cboDevices.count() > 0: cboDevices.clear()

            device: iDevice
            for device in devices:
                trace(f"adding device to cbo {device.id}: {device.name}")
                cboDevices.addItem(device.name, userData=device.id)

        finally:
            cboDevices.blockSignals(False)
            index = cboDevices.findData(currentKey)
            cboDevices.setCurrentIndex(max(index, 0))

    def _onCBODeviceChange(self, text: str):
        cboDevice: QComboBox = self._cboDevices
        index: int = cboDevice.findText(text)
        key: str = cboDevice.itemData(index)
        self.settings.setValue(_CFG_PERSIST_DEVICE, key)

        trace(f"Changed chosen device to {text}-{key}")
        changingTask: Task = self._deviceChangingTask
        if changingTask is not None and not changingTask.done():
            changingTask.cancel()

        def _onDone(task: Task):
            if task.cancelled():
                trace(f"Changed target to {key}")
                return

            streamer: iStreamer | None = self._currentStreamer
            if streamer is not None:
                streamer.unbind(self)

            streamer = task.result()
            self._currentStreamer = streamer
            streamer.bind(
                self,
                {
                    "DEVICE_STREAM_INITIALIZED": self._onDeviceStreamInitialized,
                    "FRAME": self._onFrame,
                }
            )
            trace(f"Changed device to {key}")

        changingTask = createTask(self._deviceChanging, key)
        changingTask.add_done_callback(_onDone)
        self._deviceChangingTask = changingTask

    def _onFrame(self, streamer: iStreamer, image: QImage):
        if streamer is not self._currentStreamer:
            return
        with self._frameMailboxLock:
            self._latestFrame = image
        self.frameReady.emit()

    def _presentLatestFrame(self) -> None:
        with self._frameMailboxLock:
            image: QImage | None = self._latestFrame
            self._latestFrame = None
        if image is None or image.isNull(): return
        self._streamView.present(image)

    async def _onDeviceStreamInitialized(self, device: iSCRCPY):
        trace(f"DEVICE INITIALIZED {device.encode()}")

    async def _deviceChanging(self, key: str):
        trace(f"Device changing... {key}")
        streamer: iStreamer = self.mainwindow.services.getStreamer(key)
        return streamer

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()

        self.frameReady.connect(
            self._presentLatestFrame,
            Qt.ConnectionType.QueuedConnection,
        )

        expandingPolicy: QSizePolicy.Policy = QSizePolicy.Policy.Expanding

        self.Layout.setDirection(QBoxLayout.Direction.LeftToRight)

        cboDevices: QComboBox = QComboBox(placeholderText="[select device]")
        cboDevices.currentTextChanged.connect(self._onCBODeviceChange)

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
        sideWidget.setFixedWidth(250)
        sideWidget.setLayout(sideLayout)
        
        self.addWidget(sideWidget)

        self._cboDevices: QComboBox = cboDevices

        sideWidget.setFixedWidth(250)
        sideWidget.setLayout(sideLayout)
        
        self.addWidget(sideWidget)

        self._cboDevices: QComboBox = cboDevices

        sideWidget.setFixedWidth(250)
        sideWidget.setLayout(sideLayout)
        
        self.addWidget(sideWidget)

        self._cboDevices: QComboBox = cboDevices

    