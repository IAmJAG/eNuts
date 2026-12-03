# ==================================================================================
from __future__ import annotations

from jAGFx.workflow import workflowMethod

# ==================================================================================
from asyncio import Task

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QBoxLayout, QComboBox, QSizePolicy, QWidget

# ==================================================================================
from fluxCore.device import SCRCPYDevice
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from fluxCore.types.interface.device import iDevice
from jAGFx.types import eProxyState
from jAGFx.types.interface.services import iSubscription

# ==================================================================================
from ...types.interface.application import iENUTSServices, iShell
from ...types.interface.services import iDeviceManager, iStreamer
from .__playbackBase import PlaybackBase


# ==================================================================================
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

    def _onDeviceChanged(self, text: str):
        index: int = self._cboDevices.findText(text)
        if index != -1:
            deviceId: str = self._cboDevices.itemData(index)
            self._setDevice(deviceId)

    def _setDevice(self, deviceId: str, cfg: iSCRCPYConfig | None = None):        
        main: iShell = self.mainwindow        
        host: iENUTSServices = main.services        
        
        if deviceId is None or deviceId == "":
            warning("No device selected")
            return

        deviceManager: iSubscription | iDeviceManager = host.deviceManager
        if deviceId not in deviceManager.devices:
            warning(f"Device with id '{deviceId}' not found in device manager")
            return

        async def _getStreamer(deviceId: str) -> iStreamer:
            device: iDevice = deviceManager.devices[deviceId]
            trace(f"Getting streamer for device '{device.name}' with id '{device.id}'", color="red")
            return host.getStreamer(clientId=device.id)

        def cleanupTask(task: Task):
            if task is not None and task.done():
                self._setDeviceTask = None
                try:
                    streamer: iStreamer = task.result()  # Raise exception if any
                    if not streamer.isRunning:
                        trace(f"Streamer for device '{deviceId}' is not running, waiting to start...", color="red")
                        def _onStateChanged(newValue: eProxyState, oldValue: eProxyState):
                            if newValue == eProxyState.ACTIVE:
                                trace(f"Streamer for device '{deviceId}' is now active", color="red")
                                streamer.unsubscribe("STATE_CHANGED", _onStateChanged)
                                streamer.start(cfg)
                                
                        streamer.subscribe("STATE_CHANGED", _onStateChanged)    

                    else:
                        trace(f"Streamer for device '{deviceId}' is already running", color="red")
                        streamer.start(cfg)

                    # self._bindStreamer(streamer)
                    
                except Exception as e:  # noqa: BLE001
                    error("Error in device selection task", e)
            
        task: Task = self._setDeviceTask
        if task is not None and not task.done():
            warning("Cancelling previous device selection task")
            task.cancel()
            self._setDeviceTask = None

        trace(f"Setting device to '{deviceId}'", color="red")
        task = createTask(_getStreamer, deviceId=deviceId)
        task.add_done_callback(cleanupTask)
        self._setDeviceTask = task

    async def _onDevicesListInitialized(self, devices: list[iDevice]):
        if len(devices) > 0:
            self._cboDevices.clear()
            device: SCRCPYDevice
            for device in devices:
                device.updateInfo()
                self._cboDevices.addItem(device.name, userData=device.id)

    async def _onDeviceAdded(self, device: iDevice):                
        self._cboDevices.addItem(device.name, userData=device.id)
    
    async def _onDeviceRemoved(self, device: iDevice):
        index: int = self._cboDevices.findData(device.id)
        self._cboDevices.removeItem(index)

    def _bindDevices(self):
        main: iShell = self.mainwindow
        deviceManager: iSubscription | iDeviceManager = main.services.deviceManager
        deviceManager.subscribe("DEVICE_LIST_INITIALIZED", self._onDevicesListInitialized)
        deviceManager.subscribe("DEVICE_ADDED", self._onDeviceAdded)
        deviceManager.subscribe("DEVICE_REMOVED", self._onDeviceRemoved)

    @workflowMethod
    def BindComponents(self):
        super().BindComponents()
        self._bindDevices()        

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        expandingPolicy: QSizePolicy.Policy = QSizePolicy.Policy.Expanding

        self.Layout.setDirection(QBoxLayout.Direction.LeftToRight)
        
        cboDevices: QComboBox = QComboBox(placeholderText="[select device]")
        cboDevices.currentTextChanged.connect(self._onDeviceChanged)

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
