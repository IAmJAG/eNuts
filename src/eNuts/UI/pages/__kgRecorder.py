# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from threading import Lock
from time import monotonic_ns
from typing import Optional
from uuid import UUID

# ==================================================================================
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QImage, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QLabel,
    QPushButton,
    QSizePolicy,
    QWidget,
)

# ==================================================================================
from fluxCore.action.android.enums import eKeyCode, eKeyState, eMetaState
from fluxCore.action.android.gesture import Tap, Touch
from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
from fluxCore.geometry import Point
from fluxCore.types.interface.device import iDevice, iSCRCPY
from jAGFx.logging import error, trace, verbose
from jAGFx.workflow import workflow, workflowMethod
from utilities import createTask
from jAGQt.widgets.commandBar import CommandBarButton

# ==================================================================================
from ...services.serviceMessasges.streamer import RecordingControl, RecordingControlAck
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
    recordingStateChanged: Signal = Signal(str)  # state name
    recordingError: Signal = Signal(str)  # error message
    def __init__(
        self, title: str, description: str, icon: Optional[ICON_TYPE] = None,
        commandBarOn: bool = True, id: str | None = None, *args, **kwargs,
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

        # Pending acknowledgement tracking: correlationId + command of in-flight request
        self._pendingAckCorrelationId: UUID | None = None
        self._pendingAckCommand: RecordingControl.Command | None = None

        # UI elements
        self._btnStartStop: QPushButton | None = None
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
                self._btnStartStop.setStyleSheet("background-color: #cc3333; color: white; font-weight: bold;")
            else:
                self._btnStartStop.setText("Start Recording")
                self._btnStartStop.setStyleSheet("background-color: #339933; color: white; font-weight: bold;")
            self._btnStartStop.setEnabled(self._recordingState in (eRecorderState.IDLE, eRecorderState.RECORDING))
        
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
        # Stop recording if active
        if self._recordingState == eRecorderState.RECORDING: self._stopRecording()
        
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
                    "RECORDING_CONTROL_ACK": self._onRecordingControlAck,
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

    # region [RECORDING CONTROL]
    def _startRecording(self) -> None:
        """Start a new recording session.

        Does not transition to RECORDING until Tensor confirms START via
        RecordingControlAck. Stays in IDLE while awaiting confirmation.
        """
        if self._recordingState != eRecorderState.IDLE:
            return
        if self._currentStreamer is None:
            self.recordingError.emit("No device stream active")
            return

        # Send RecordingControl START message to StreamerProxy
        # The Streamer will forward to Tensor which manages the recording session
        width = getattr(self._currentStreamer, 'width', 0)
        height = getattr(self._currentStreamer, 'height', 0)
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
        # Track pending acknowledgement; UI stays in IDLE until Tensor confirms
        self._pendingAckCorrelationId = message.correlationId
        self._pendingAckCommand = RecordingControl.Command.START
        verbose(f"Recording start requested: session={self._sessionId}")

        # Dispatch asynchronously
        createTask(self._currentStreamer.dispatch, message)

    def _stopRecording(self) -> None:
        """Stop the current recording session.

        Transitions to STOPPING immediately and remains there until Tensor
        confirms STOP via RecordingControlAck, at which point UI moves to IDLE.
        """
        if self._recordingState != eRecorderState.RECORDING:
            return
        if self._currentStreamer is None:
            return

        # Send RecordingControl STOP message
        message = RecordingControl(
            command=RecordingControl.Command.STOP,
            deviceId=self._currentStreamer.clientId,
            ownerId=self._currentStreamer.clientId,
        )

        self._setRecordingState(eRecorderState.STOPPING)
        verbose(f"Recording stop requested: session={self._sessionId}")

        # Track pending acknowledgement; UI stays in STOPPING until Tensor confirms
        self._pendingAckCorrelationId = message.correlationId
        self._pendingAckCommand = RecordingControl.Command.STOP

        createTask(self._currentStreamer.dispatch, message)

    def _onRecordingControlAck(self, message: RecordingControlAck) -> None:
        """Handle RecordingControl acknowledgement from Tensor.

        Updates UI state only after backend confirmation. On failure, emits
        an error and returns to a safe state without falsely showing IDLE.
        """
        # Ignore acks that do not match our in-flight request
        if self._pendingAckCorrelationId is None:
            return
        if message.correlationId != self._pendingAckCorrelationId:
            return

        command = self._pendingAckCommand
        self._pendingAckCorrelationId = None
        self._pendingAckCommand = None

        if command == RecordingControl.Command.START:
            if message.success:
                self._setRecordingState(eRecorderState.RECORDING)
                verbose(f"Recording START confirmed: session={self._sessionId}")
            else:
                errMsg = message.errorMessage or "Start failed"
                self.recordingError.emit(errMsg)
                error(f"Recording start rejected: {errMsg}")
                # Stay in IDLE; session was not created
                verbose("Recording start denied by Tensor")
        elif command == RecordingControl.Command.STOP:
            if message.success:
                self._setRecordingState(eRecorderState.IDLE)
                verbose(f"Recording STOP confirmed: session={self._sessionId}")
            else:
                errMsg = message.errorMessage or "Stop failed"
                self.recordingError.emit(errMsg)
                error(f"Recording stop rejected: {errMsg}")
                # Remain in STOPPING; do not falsely show IDLE
                verbose("Recording stop denied by Tensor; remaining STOPPING")

    # endregion

    # region [INPUT HANDLING]
    def _onKeyPress(self, event: QKeyEvent) -> None:
        """Handle key press from GLCanvas.

        Captures the input intent at the Qt event source with a monotonic
        timestamp. Creates a single InjectKeyPress (DOWN) action — never
        an InjectKey which emits both DOWN and UP.
        """
        if not self._recordingState == eRecorderState.RECORDING:
            return
        if not self._streamView.hasFocus():
            return  # Only capture keys when stream view has focus

        key = event.key()

        # Track modifier state for meta-state reporting
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            self._updateMetaStateFromQt(key, pressed=True)
            return

        # Map Qt key to Android keycode
        lKeyCode = self._qtKeyToAndroid(key)
        if lKeyCode is None:
            return

        # Capture source timestamp BEFORE any asynchronous dispatch
        lEventTimestampNs = monotonic_ns()
        lMetaState = self._qtModifiersToMetaState()
        lAction = InjectKeyPress(lKeyCode, metaState=lMetaState)
        self._dispatchInputAction(lAction, lEventTimestampNs)

    def _onKeyRelease(self, event: QKeyEvent) -> None:
        """Handle key release from GLCanvas.

        Captures the input intent at the Qt event source with a monotonic
        timestamp. Creates a single InjectKeyRelease (UP) action.
        Only captures when stream view has focus (consistent with _onKeyPress
        and _onMousePress) to avoid orphaned UP events without matching DOWN.
        """
        if not self._recordingState == eRecorderState.RECORDING:
            return
        if not self._streamView.hasFocus():
            return  # Only capture keys when stream view has focus

        key = event.key()

        # Track modifier state for meta-state reporting
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            self._updateMetaStateFromQt(key, pressed=False)
            return

        # Map Qt key to Android keycode
        lKeyCode = self._qtKeyToAndroid(key)
        if lKeyCode is None:
            return

        # Capture source timestamp BEFORE any asynchronous dispatch
        lEventTimestampNs = monotonic_ns()
        lMetaState = self._qtModifiersToMetaState()
        lAction = InjectKeyRelease(lKeyCode, metaState=lMetaState)
        self._dispatchInputAction(lAction, lEventTimestampNs)

    def _onMousePress(self, event: QMouseEvent) -> None:
        """Handle mouse press from GLCanvas."""
        if not self._recordingState == eRecorderState.RECORDING:
            return
        if not self._streamView.hasFocus():
            return

        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None:
            return  # Outside image area

        nx, ny = normalized
        self._lastMousePos = (nx, ny)
        self._mousePressed = True

        # Capture source timestamp BEFORE any asynchronous dispatch
        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.DOWN, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _onMouseMove(self, event: QMouseEvent) -> None:
        """Handle mouse move from GLCanvas."""
        if not self._recordingState == eRecorderState.RECORDING:
            return
        if not self._mousePressed:
            return

        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None:
            return  # Outside image area

        nx, ny = normalized
        self._lastMousePos = (nx, ny)

        # Capture source timestamp BEFORE any asynchronous dispatch
        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.MOVE, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _onMouseRelease(self, event: QMouseEvent) -> None:
        """Handle mouse release from GLCanvas.

        Always clears the pressed state — even when released outside the
        image area — so a subsequent press is not blocked by a stale
        _mousePressed flag.
        """
        if not self._recordingState == eRecorderState.RECORDING:
            return
        if not self._mousePressed:
            return

        # Always clear press state first, even if release is outside image
        self._lastMousePos = None
        self._mousePressed = False

        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None:
            return  # Outside image area — state already cleared above

        nx, ny = normalized

        # Capture source timestamp BEFORE any asynchronous dispatch
        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.UP, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _mapToNormalized(self, x: float, y: float) -> tuple[float, float] | None:
        """Map widget coordinates to normalized image coordinates."""
        if self._streamView is None:
            return None
        return self._streamView.widgetToNormalized(x, y)

    def _qtKeyToAndroid(self, qtKey: int) -> eKeyCode | None:
        """Map Qt key codes to Android keycodes."""
        # Basic mapping for common keys
        mapping = {
            Qt.Key.Key_Escape: eKeyCode.KEYCODE_BACK,
            Qt.Key.Key_Home: eKeyCode.KEYCODE_HOME,
            Qt.Key.Key_Menu: eKeyCode.KEYCODE_MENU,
            Qt.Key.Key_VolumeDown: eKeyCode.KEYCODE_VOLUME_DOWN,
            Qt.Key.Key_VolumeUp: eKeyCode.KEYCODE_VOLUME_UP,
            Qt.Key.Key_PowerOff: eKeyCode.KEYCODE_POWER,
            Qt.Key.Key_Enter: eKeyCode.KEYCODE_ENTER,
            Qt.Key.Key_Return: eKeyCode.KEYCODE_ENTER,
            Qt.Key.Key_Tab: eKeyCode.KEYCODE_TAB,
            Qt.Key.Key_Space: eKeyCode.KEYCODE_SPACE,
            Qt.Key.Key_Delete: eKeyCode.KEYCODE_DEL,
            Qt.Key.Key_Backspace: eKeyCode.KEYCODE_DEL,
        }
        return mapping.get(qtKey)

    def _updateMetaStateFromQt(self, qtKey: int, pressed: bool) -> None:
        """Update the local modifier-tracking state for meta-state reporting.

        Qt modifier keys (Control, Shift, Alt, Meta) are tracked locally so that
        when a non-modifier key event is dispatched, the current modifier state
        can be mapped to Android eMetaState and reported with the event.
        """
        lMod = self._qtKeyToModifier(qtKey)
        if lMod is None:
            return  # Not a recognized modifier key
        if pressed:
            self._keyModifiers |= lMod
        else:
            self._keyModifiers &= ~lMod

    def _qtKeyToModifier(self, qtKey: int) -> Qt.KeyboardModifier | None:
        """Map a Qt key code to its corresponding KeyboardModifier flag.

        Qt.Key.Key_Control/Shift/Alt/Meta are key codes, not modifier flags.
        They must be mapped to Qt.KeyboardModifier.ControlModifier/ShiftModifier/
        AltModifier/MetaModifier respectively. Directly casting a Qt.Key to
        Qt.KeyboardModifier produces incorrect values because the enum
        numeric ranges do not overlap.
        """
        mapping = {
            Qt.Key.Key_Control: Qt.KeyboardModifier.ControlModifier,
            Qt.Key.Key_Shift: Qt.KeyboardModifier.ShiftModifier,
            Qt.Key.Key_Alt: Qt.KeyboardModifier.AltModifier,
            Qt.Key.Key_Meta: Qt.KeyboardModifier.MetaModifier,
        }
        return mapping.get(qtKey)

    def _qtModifiersToMetaState(self) -> eMetaState:
        """Map currently-held Qt keyboard modifiers to Android eMetaState.

        Only modifiers that have a direct Android equivalent are mapped.
        Unsupported modifiers are silently dropped (no false claims of capture).
        Returns eMetaState.NONE when no modifiers are active.
        """
        lMeta = eMetaState.NONE

        if self._keyModifiers & Qt.KeyboardModifier.ControlModifier:
            lMeta |= eMetaState.CTRL_ON
        if self._keyModifiers & Qt.KeyboardModifier.ShiftModifier:
            lMeta |= eMetaState.SHIFT_ON
        if self._keyModifiers & Qt.KeyboardModifier.AltModifier:
            lMeta |= eMetaState.ALT_ON
        if self._keyModifiers & Qt.KeyboardModifier.MetaModifier:
            lMeta |= eMetaState.META_ON

        return lMeta

    def _dispatchInputAction(self, action, eventTimestampNs: int) -> None:
        """Dispatch an input action to the StreamerProxy with its source timestamp.

        The eventTimestampNs is captured at the UI event handler (the source of
        input intent) and preserved through IPC. It is NOT the Message.timestamp
        (which is message-construction/transport time).
        """
        if self._currentStreamer is None:
            return
        try:
            createTask(
                self._currentStreamer.dispatchInputEvent,
                action,
                eventTimestampNs,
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

        # Connect input signals from GLCanvas
        self._streamView.keyPressed.connect(self._onKeyPress)
        self._streamView.keyReleased.connect(self._onKeyRelease)
        self._streamView.mousePressed.connect(self._onMousePress)
        self._streamView.mouseMoved.connect(self._onMouseMove)
        self._streamView.mouseReleased.connect(self._onMouseRelease)

        expandingPolicy: QSizePolicy.Policy = QSizePolicy.Policy.Expanding

        self.Layout.setDirection(QBoxLayout.Direction.LeftToRight)

        # Left side: device selector and recording controls
        cboDevices: QComboBox = QComboBox(placeholderText="[select device]")
        cboDevices.currentTextChanged.connect(self._onCBODeviceChange)

        self._lblState = QLabel("State: Idle")
        self._lblState.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lblState.setWordWrap(True)

        self._btnStartStop = CommandBarButton("Start Recording")
        self._btnStartStop.setMinimumHeight(40)
        self._btnStartStop.clicked.connect(self._toggleRecording)

        sideLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        sideLayout.setContentsMargins(8, 8, 8, 8)
        sideLayout.setSpacing(8)

        sideLayout.addWidget(QLabel("Device:"))
        sideLayout.addWidget(cboDevices)
        sideLayout.addSpacing(16)
        sideLayout.addWidget(self._lblState)
        sideLayout.addStretch()

        sideWidget: QWidget = QWidget()
        sideWidget.setSizePolicy(QSizePolicy.Policy.Fixed, expandingPolicy)
        sideWidget.setFixedWidth(280)
        sideWidget.setLayout(sideLayout)

        self.addWidget(sideWidget)

        self._cboDevices = cboDevices
        self._updateUIState()
        self.addCommand(self._btnStartStop)

    def _toggleRecording(self) -> None:
        # Ignore toggles while awaiting backend acknowledgement
        if self._pendingAckCorrelationId is not None:
            return
        if self._recordingState == eRecorderState.IDLE:
            self._startRecording()
        elif self._recordingState == eRecorderState.RECORDING:
            self._stopRecording()
