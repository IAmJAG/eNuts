# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from collections import defaultdict
from os import path
from threading import Lock
from time import monotonic_ns
from typing import Optional

# ==================================================================================
from cv2 import imwrite
from numpy import array_equal, ndarray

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
from torch import Tensor
from torch import device as torchDevice
from torch import from_numpy as fromNumpy

# ==================================================================================
from fluxCore.action.android.enums import eKeyCode, eKeyState, eMetaState
from fluxCore.action.android.gesture import Tap, Touch
from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
from fluxCore.geometry import Point
from fluxCore.policy.gameObject import GameObjectCore
from fluxCore.policy.transformers import letterBox
from fluxCore.types.interface.device import iDevice, iSCRCPY
from jAGFx.logging import error, trace, verbose
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.types.interface.widgets.commandBar import iCommandBarButton, iCommandBarGroup
from jAGQt.widgets.commandBar import CommandBarButton, CommandBarGroup
from utilities import createTask

# ==================================================================================
from ...types import ICON_TYPE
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
    def __init__(
        self, title: str, description: str, icon: Optional[ICON_TYPE] = None,
        commandBarOn: bool = True, id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(title, description, icon, commandBarOn, id, *args, **kwargs)

        self._deviceChangingTask: Task | None = None
        self._currentStreamer: iStreamer | None = None
        self._latestFrame: QImage | None = None
        self._frameMailboxLock: Lock = Lock()

        self._lastMousePos: tuple[float, float] | None = None
        self._mousePressed: bool = False
        self._keyModifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier

        # UI elements
        self._btnStartStop: QPushButton | None = None
        self._lblState: QLabel | None = None
        self._cboDevices: QComboBox | None = None

        # In __init__
        self._perfFrames: int = 0
        self._perfTotals: dict[str, int] = defaultdict(int)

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
        verbose(f"{self.Name} deactivating")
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
        debug(f"Devices List Initialized count={len(devices)} : -> selected: {currentKey}")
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

    def _recordPerf(self, timings: dict[str, int]) -> None:
        self._perfFrames += 1

        for name, elapsed in timings.items():
            self._perfTotals[name] += elapsed

        if self._perfFrames < 120:
            return

        averages = {
            name: round(total / self._perfFrames / 1_000_000, 3)
            for name, total in self._perfTotals.items()
        }

        trace(f"FRAME PERF ms/frame: {averages}")

        self._perfFrames = 0
        self._perfTotals.clear()

    def _infer(self, frame: ndarray) -> dict[str, int]:
        timings: dict[str, int] = {}

        device: torchDevice = torchDevice("cuda:0")

        start = monotonic_ns()
        image: Tensor = fromNumpy(frame[:, :, ::-1].copy())
        image = image.permute(2, 0, 1).unsqueeze(0).to(device)
        timings["tensor_conversion"] = monotonic_ns() - start

        start = monotonic_ns()
        batch: Tensor = letterBox(
            image,
            targetWidth=640,
            targetHeight=384,
        )
        timings["letterbox"] = monotonic_ns() - start

        start = monotonic_ns()
        prediction = self._detector.infer(batch)
        timings["inference"] = monotonic_ns() - start

        return timings

    def _onFrame(self, streamer: iStreamer, frame: ndarray):
        if streamer is not self._currentStreamer:
            return

        timings: dict[str, int] = {}

        # Time waiting for the mailbox lock
        start = monotonic_ns()
        self._frameMailboxLock.acquire()
        timings["lock_wait"] = monotonic_ns() - start

        try:
            frameStart = monotonic_ns()

            if frame.ndim != 3 or frame.shape[2] != 3:
                raise ValueError(
                    f"Unsupported decoded frame shape: {frame.shape}"
                )

            # Inference
            timings.update(self._infer(frame))

            # QImage construction and ownership copy
            start = monotonic_ns()

            height, width, _ = frame.shape
            bytesPerLine: int = int(frame.strides[0])

            image: QImage = QImage(
                frame.data,
                width,
                height,
                bytesPerLine,
                QImage.Format.Format_RGB888,
            ).copy()

            timings["qimage_copy"] = monotonic_ns() - start

            self._latestFrame = image
            self._cmdScrSht.setEnabled(image is not None)

            timings["frame_processing"] = monotonic_ns() - frameStart

        finally:
            self._frameMailboxLock.release()

        # Signal emission is measured separately
        start = monotonic_ns()
        self.frameReady.emit()
        timings["frame_signal"] = monotonic_ns() - start

        # Aggregate measurements
        self._recordPerf(timings)
        
    def _presentLatestFrame(self) -> None:
        with self._frameMailboxLock:
            image: QImage | None = self._latestFrame

        if image is None or image.isNull(): return        
        self._streamView.present(image)

    async def _onDeviceStreamInitialized(self, device: iSCRCPY):
        trace(f"DEVICE INITIALIZED {device.encode()}")
        self._detector: GameObjectCore = GameObjectCore()

    async def _deviceChanging(self, key: str):
        trace(f"Device changing... {key}")
        streamer: iStreamer = self.mainwindow.services.getStreamer(key)
        return streamer

    # region [INPUT HANDLING]
    def _onKeyPress(self, event: QKeyEvent) -> None:        
        if not self._streamView.hasFocus(): return

        key = event.key()

        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            self._updateMetaStateFromQt(key, pressed=True)
            return

        keycode = self._qtKeyToAndroid(key)
        if keycode is None: return

        timeStampNs = monotonic_ns()
        metaState = self._qtModifiersToMetaState()
        action = InjectKeyPress(keycode, metaState=metaState)
        self._dispatchInputAction(action, timeStampNs)

    def _onKeyRelease(self, event: QKeyEvent) -> None:
        if not self._streamView.hasFocus(): return

        key = event.key()
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt, Qt.Key.Key_Meta):
            self._updateMetaStateFromQt(key, pressed=False)
            return

        keycode = self._qtKeyToAndroid(key)
        if keycode is None: return

        # Capture source timestamp BEFORE any asynchronous dispatch
        timeStampNs = monotonic_ns()
        metaState = self._qtModifiersToMetaState()
        action = InjectKeyRelease(keycode, metaState=metaState)
        self._dispatchInputAction(action, timeStampNs)

    def _onMousePress(self, event: QMouseEvent) -> None:
        if not self._streamView.hasFocus(): return
        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None: return

        nx, ny = normalized
        self._lastMousePos = (nx, ny)
        self._mousePressed = True
        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.DOWN, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _onMouseMove(self, event: QMouseEvent) -> None:
        """Handle mouse move from GLCanvas."""
        if not self._mousePressed: return
        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None: return

        nx, ny = normalized
        self._lastMousePos = (nx, ny)

        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.MOVE, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _onMouseRelease(self, event: QMouseEvent) -> None:
        if not self._mousePressed: return

        self._lastMousePos = None
        self._mousePressed = False
        normalized = self._mapToNormalized(event.position().x(), event.position().y())
        if normalized is None: return

        nx, ny = normalized
        lEventTimestampNs = monotonic_ns()
        action = Touch(eKeyState.UP, nx, ny, resolution=Point(self._currentStreamer.width, self._currentStreamer.height))
        self._dispatchInputAction(action, lEventTimestampNs)

    def _mapToNormalized(self, x: float, y: float) -> tuple[float, float] | None:
        if self._streamView is None: return None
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
        if self._currentStreamer is None: return
        try:
            createTask(self._currentStreamer.dispatchInputEvent, action, eventTimestampNs)

        except Exception as ex:
            error(f"Failed to dispatch input action: {ex}")            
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

        grp: iCommandBarGroup = CommandBarGroup("basic")
        scrSht: iCommandBarButton | QPushButton = CommandBarButton("Screenshot")
        scrSht.clicked.connect(self._saveImage)
        scrSht.setEnabled(False)

        self.addCommand(scrSht, group=grp)
        self.addCommandStretch()

        self._cboDevices = cboDevices
        self._cmdScrSht: iCommandBarButton | QPushButton = scrSht

    def _saveImage(self):        
        if self._latestFrame is not None:
            saveDir: str = "D:\\images\\lordnine\\"
            saveFilename: str = f"{monotonic_ns()}.png"
            fileName: str = path.join(saveDir, saveFilename)
            try:
                img: QImage = self._latestFrame                
                trace(f"saving {fileName}")            
                img.save(fileName)

            except Exception as ex:
                error(f"Failed to save {fileName}...")
