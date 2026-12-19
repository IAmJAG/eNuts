# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from threading import Lock
from time import monotonic_ns
from typing import Optional

# ==================================================================================
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QImage, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QLabel,
    QSizePolicy,
    QWidget,
)

# ==================================================================================
from fluxCore.action.android.enums import eKeyCode, eKeyState
from fluxCore.action.android.gesture import Tap, Touch
from fluxCore.action.android.injectKey import InjectKey
from fluxCore.geometry import Point
from fluxCore.types.interface.device import iDevice, iSCRCPY
from jAGFx.logging import error, trace, verbose
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.widgets.commandBar import CommandBarButton
from utilities import createTask

# ==================================================================================
from ...services.serviceMessasges.streamer import RecordingControl
from ...types import ICON_TYPE, eRecorderState
from ...types.interface.application import iShell
from ...types.interface.services import iDeviceManager, iStreamer
from .__playbackBase import PlaybackBase

# ==================================================================================
_CFG_PERSIST_DEVICE: str = "KG_DEVICE"
# ==================================================================================


# ==================================================================================
@workflow("InitializeUI")
class KGRecorder(PlaybackBase):
    """KG Recorder page: captures device stream and user input for synchronized recording."""

    frameReady: Signal = Signal()
    recordingStateChanged: Signal = Signal(str)
    recordingError: Signal = Signal(str)

    def __init__(
        self,
        title: str,
        description: str,
        icon: Optional[ICON_TYPE] = None,
        commandBarOn: bool = True,
        id: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(title, description, icon, commandBarOn, id, *args, **kwargs)
        self._deviceChangingTask: Task | None = None
        self._currentStreamer: iStreamer | None = None
        self._latestFrame: QImage | None = None
        self._frameMailboxLock: Lock = Lock()

        self._recordingState: eRecorderState = eRecorderState.IDLE
        self._sessionId: str | None = None
        self._sessionStartNs: int = 0
        self._lastMousePos: tuple[float, float] | None = None
        self._mousePressed: bool = False
        self._keyModifiers: Qt.KeyboardModifiers = Qt.KeyboardModifier.NoModifier

        # UI elements
        self._btnStartStop: CommandBarButton | None = None
        self._lblState: QLabel | None = None
        self._cboDevices: QComboBox | None = None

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

    @property
    def recordingState(self) -> eRecorderState:
        return self._recordingState

    def _setRecordingState(self, state: eRecorderState) -> None:
        if self._recordingState != state:
            self._recordingState = state
            self.recordingStateChanged.emit(state.value)
            self._updateUIState()

    def _updateUIState(self) -> None:
        # TODO: Do this in QSS
        if self._btnStartStop is not None:
            if self._recordingState == eRecorderState.RECORDING:
                self._btnStartStop.setText("Stop Recording")
                self._btnStartStop.setStyleSheet(
                    "background-color: #cc3333; color: white; font-weight: bold;"
                )
            else:
                self._btnStartStop.setText("Start Recording")
                self._btnStartStop.setStyleSheet(
                    "background-color: #339933; color: white; font-weight: bold;"
                )

            self._btnStartStop.setEnabled(
                self._recordingState
                in (
                    eRecorderState.IDLE,
                    eRecorderState.RECORDING,
                )
            )

        if self._lblState is not None:
            self._lblState.setText(f"State: {self._recordingState.value}")

            if self._recordingState == eRecorderState.ERROR:
                self._lblState.setStyleSheet("color: #cc3333; font-weight: bold;")
            elif self._recordingState == eRecorderState.RECORDING:
                self._lblState.setStyleSheet("color: #339933; font-weight: bold;")
            else:
                self._lblState.setStyleSheet("")

    def deactivate(self):
        verbose(f"{self.Name} deactivating")

        if self._recordingState == eRecorderState.RECORDING:
            self._stopRecording()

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
            self, {"DEVICE_LIST_INITIALIZED": self._onDevicesInitialized}
        )

    def _onDevicesInitialized(self, devices: list[iDevice]):
        cboDevices: QComboBox = self._cboDevices
        currentData: str = cboDevices.currentData()
        currentKey: str = (
            currentData
            if currentData
            else self.settings.value(_CFG_PERSIST_DEVICE, None)
        )

        trace(
            f"Devices List Initialized count={len(devices)} : -> selected: {currentKey}"
        )

        cboDevices.blockSignals(True)

        try:
            if cboDevices.count() > 0:
                cboDevices.clear()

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
                },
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

        if image is None or image.isNull():
            return

        self._streamView.present(image)

    async def _onDeviceStreamInitialized(self, device: iSCRCPY):
        trace(f"DEVICE INITIALIZED {device.encode()}")

    async def _deviceChanging(self, key: str):
        trace(f"Device changing... {key}")
        streamer: iStreamer = self.mainwindow.services.getStreamer(key)
        return streamer

    # region [RECORDING CONTROL]

    def _startRecording(self) -> None:
        """Start a new recording session."""
        if self._recordingState != eRecorderState.IDLE:
            return

        if self._currentStreamer is None:
            self.recordingError.emit("No device stream active")
            return

        width = getattr(self._currentStreamer, "width", 0)
        height = getattr(self._currentStreamer, "height", 0)

        if width <= 0 or height <= 0:
            width = 1920
            height = 1080

        message = RecordingControl(
            command=RecordingControl.Command.START,
            deviceId=self._currentStreamer.clientId,
            ownerId=self._currentStreamer.clientId,
            width=width,
            height=height,
        )

        self._sessionId = f"kgrec_{monotonic_ns()}"
        self._sessionStartNs = monotonic_ns()

        self._setRecordingState(eRecorderState.RECORDING)
        verbose(f"Recording start requested: session={self._sessionId}")

        createTask(self._currentStreamer.dispatch, message)

    def _stopRecording(self) -> None:
        """Stop the current recording session."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        if self._currentStreamer is None:
            return

        message = RecordingControl(
            command=RecordingControl.Command.STOP,
            deviceId=self._currentStreamer.clientId,
            ownerId=self._currentStreamer.clientId,
        )

        self._setRecordingState(eRecorderState.STOPPING)
        verbose(f"Recording stop requested: session={self._sessionId}")

        createTask(self._currentStreamer.dispatch, message)

        QTimer.singleShot(
            1000,
            lambda: self._setRecordingState(eRecorderState.IDLE)
            if self._recordingState == eRecorderState.STOPPING
            else None,
        )

    # endregion

    # region [INPUT HANDLING]

    def _onKeyPress(self, event: QKeyEvent) -> None:
        """Handle key press from GLCanvas."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        if not self._streamView.hasFocus():
            return

        key = event.key()

        if key in (
            Qt.Key.Key_Control,
            Qt.Key.Key_Shift,
            Qt.Key.Key_Alt,
            Qt.Key.Key_Meta,
        ):
            self._keyModifiers |= Qt.KeyboardModifier(key)
            return

        keyCode = self._qtKeyToAndroid(key)

        if keyCode is not None:
            action = InjectKey(keyCode)
            self._dispatchInputAction(action)

    def _onKeyRelease(self, event: QKeyEvent) -> None:
        """Handle key release from GLCanvas."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        key = event.key()

        if key in (
            Qt.Key.Key_Control,
            Qt.Key.Key_Shift,
            Qt.Key.Key_Alt,
            Qt.Key.Key_Meta,
        ):
            self._keyModifiers &= ~Qt.KeyboardModifier(key)
            return

        keyCode = self._qtKeyToAndroid(key)

        if keyCode is not None:
            action = InjectKey(keyCode, releaseDelay=0.05)
            self._dispatchInputAction(action)

    def _onMousePress(self, event: QMouseEvent) -> None:
        """Handle mouse press from GLCanvas."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        if not self._streamView.hasFocus():
            return

        normalized = self._mapToNormalized(
            event.position().x(),
            event.position().y(),
        )

        if normalized is None:
            return

        nx, ny = normalized
        self._lastMousePos = (nx, ny)
        self._mousePressed = True

        action = Touch(
            eKeyState.DOWN,
            nx,
            ny,
            resolution=Point(
                self._currentStreamer.width,
                self._currentStreamer.height,
            ),
        )

        self._dispatchInputAction(action)

    def _onMouseMove(self, event: QMouseEvent) -> None:
        """Handle mouse move from GLCanvas."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        if not self._mousePressed:
            return

        normalized = self._mapToNormalized(
            event.position().x(),
            event.position().y(),
        )

        if normalized is None:
            return

        nx, ny = normalized
        self._lastMousePos = (nx, ny)

        action = Touch(
            eKeyState.MOVE,
            nx,
            ny,
            resolution=Point(
                self._currentStreamer.width,
                self._currentStreamer.height,
            ),
        )

        self._dispatchInputAction(action)

    def _onMouseRelease(self, event: QMouseEvent) -> None:
        """Handle mouse release from GLCanvas."""
        if self._recordingState != eRecorderState.RECORDING:
            return

        if not self._mousePressed:
            return

        normalized = self._mapToNormalized(
            event.position().x(),
            event.position().y(),
        )

        if normalized is None:
            return

        nx, ny = normalized
        self._lastMousePos = None
        self._mousePressed = False

        action = Touch(
            eKeyState.UP,
            nx,
            ny,
            resolution=Point(
                self._currentStreamer.width,
                self._currentStreamer.height,
            ),
        )

        self._dispatchInputAction(action)

    def _mapToNormalized(
        self,
        x: float,
        y: float,
    ) -> tuple[float, float] | None:
        """Map widget coordinates to normalized image coordinates."""
        if self._streamView is None:
            return None

        return self._streamView.widgetToNormalized(x, y)

    def _qtKeyToAndroid(self, qtKey: int) -> eKeyCode | None:
        """Map Qt key codes to Android keycodes."""
        mapping = {
            Qt.Key.Key_Escape: eKeyCode.BACK,
            Qt.Key.Key_Home: eKeyCode.HOME,
            Qt.Key.Key_Menu: eKeyCode.MENU,
            Qt.Key.Key_VolumeDown: eKeyCode.VOLUME_DOWN,
            Qt.Key.Key_VolumeUp: eKeyCode.VOLUME_UP,
            Qt.Key.Key_PowerOff: eKeyCode.POWER,
            Qt.Key.Key_Enter: eKeyCode.ENTER,
            Qt.Key.Key_Return: eKeyCode.ENTER,
            Qt.Key.Key_Tab: eKeyCode.TAB,
            Qt.Key.Key_Space: eKeyCode.SPACE,
            Qt.Key.Key_Delete: eKeyCode.DEL,
            Qt.Key.Key_Backspace: eKeyCode.DEL,
        }

        return mapping.get(qtKey)

    def _dispatchInputAction(self, action) -> None:
        """Dispatch an input action to the StreamerProxy."""
        if self._currentStreamer is None:
            return

        try:
            createTask(
                self._currentStreamer.dispatchInputEvent,
                action,
            )
        except Exception as ex:
            error(f"Failed to dispatch input action: {ex}")
            self.recordingError.emit(f"Input dispatch failed: {ex}")

    # endregion

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()

        self.frameReady.connect(
            self._presentLatestFrame,
            Qt.ConnectionType.QueuedConnection,
        )

        self._streamView.keyPressed.connect(self._onKeyPress)
        self._streamView.keyReleased.connect(self._onKeyRelease)
        self._streamView.mousePressed.connect(self._onMousePress)
        self._streamView.mouseMoved.connect(self._onMouseMove)
        self._streamView.mouseReleased.connect(self._onMouseRelease)

        expandingPolicy: QSizePolicy.Policy = QSizePolicy.Policy.Expanding

        self.Layout.setDirection(QBoxLayout.Direction.LeftToRight)

        cboDevices: QComboBox = QComboBox(placeholderText="[select device]")
        cboDevices.currentTextChanged.connect(self._onCBODeviceChange)

        self._lblState = QLabel("State: Idle")
        self._lblState.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lblState.setWordWrap(True)

        # Start/Stop control belongs in the bottom CommandBar.
        self._btnStartStop = CommandBarButton("Start Recording")
        self._btnStartStop.setMinimumHeight(40)
        self._btnStartStop.clicked.connect(self._toggleRecording)

        self.addCommand(self._btnStartStop)

        # The right sidebar contains device and status information only.
        sideLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        sideLayout.setContentsMargins(8, 8, 8, 8)
        sideLayout.setSpacing(8)

        sideLayout.addWidget(QLabel("Device:"))
        sideLayout.addWidget(cboDevices)
        sideLayout.addSpacing(16)
        sideLayout.addWidget(self._lblState)
        sideLayout.addStretch()

        sideWidget: QWidget = QWidget()
        sideWidget.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            expandingPolicy,
        )
        sideWidget.setFixedWidth(280)
        sideWidget.setLayout(sideLayout)

        self.addWidget(sideWidget)

        self._cboDevices = cboDevices
        self._updateUIState()

    def _toggleRecording(self) -> None:
        if self._recordingState == eRecorderState.IDLE:
            self._startRecording()
        elif self._recordingState == eRecorderState.RECORDING:
            self._stopRecording()
