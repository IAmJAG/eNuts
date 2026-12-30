# ==================================================================================
from __future__ import annotations

# ==================================================================================
import asyncio
from asyncio import Task
from os import makedirs, path
from pathlib import Path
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
from torch import from_numpy as fromNumpy

# ==================================================================================
from fluxCore.action.android.enums import eKeyCode, eKeyState, eMetaState
from fluxCore.action.android.gesture import Touch
from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
from fluxCore.geometry import Point
from fluxCore.policy.classifier import Classifier
from fluxCore.policy.gameObject import GameObjectCore
from fluxCore.types.interface.device import iDevice, iSCRCPY
from jAGFx.logging import error, trace, verbose
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.types.interface.widgets.commandBar import iCommandBarButton, iCommandBarGroup
from jAGQt.widgets import CanvasBase, GLCanvas
from jAGQt.widgets.commandBar import CommandBarButton, CommandBarGroup
from utilities import createTask
from utilities.types.qt import ICONTYPE

# ==================================================================================
from ...types.interface.services import iDeviceManager, iStreamer
from .__eNutsPageBase import ENUTSPageBase

# ==================================================================================
_CFG_PERSIST_DEVICE: str = "KG_DEVICE"
# ==================================================================================

# ==================================================================================
@workflow("InitializeUI")
class KGRecorder(ENUTSPageBase):
    """KG Recorder page: captures device stream and user input for synchronized recording."""
    frameReady: Signal = Signal()
    def __init__(
        self, title: str, description: str, icon: Optional[ICONTYPE] = None,
        commandBarOn: bool = True, id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(title, description, icon, commandBarOn, id, *args, **kwargs)

        self._deviceChangingTask: Task | None = None
        self._currentStreamer: iStreamer | None = None
        self._latestFrame: QImage | None = None

        self._classifier: Classifier | None = None
        self._classificationTask: Task | None = None
        self._presentationTask: Task | None = None

        self._lastMousePos: tuple[float, float] | None = None
        self._mousePressed: bool = False
        self._keyModifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier

        # UI elements
        self._btnStartStop: QPushButton | None = None
        self._lblState: QLabel | None = None
        self._cboDevices: QComboBox | None = None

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

    def _classifyScreens(self, frame: ndarray) -> None:
        task: Task | None = self._classificationTask
        if task is not None and not task.done():
            return
        self._classificationTask = createTask(self._runClassification, frame.copy())
        self._classificationTask.add_done_callback(self._onClassificationDone)

    def _onClassificationDone(self, task: Task) -> None:
        self._classificationTask = None

    async def _runClassification(self, frame: ndarray) -> None:
        try:
            classifier = await self._ensureClassifier()
            if classifier is None:
                self._lblState.setText("Classifier: no model")
                return

            loop = asyncio.get_running_loop()
            predictions = await loop.run_in_executor(
                None, classifier.infer, [frame]
            )
            if not predictions:
                self._lblState.setText("Classifier: uncertain")
                return

            result = predictions[0]
            cls: str = result["class"]
            conf: float = result["confidence"]
            trace(f"classify screen -> {cls} (confidence={conf:.3f})")
            self._lblState.setText(f"Screen: {cls} ({conf:.2f})")

        except Exception as ex:
            error(f"screen classification failed: {ex}")
            self._lblState.setText("Classifier: error")

    async def _ensureClassifier(self) -> Optional[Classifier]:
        if self._classifier is not None:
            return self._classifier

        checkpoint: Path = Path("assets/models/classifier/lordnine.pt")
        if not checkpoint.is_file():
            trace(f"classifier checkpoint not found: {checkpoint}")
            return None

        loop = asyncio.get_running_loop()
        self._classifier = Classifier(str(checkpoint), "cpu")
        trace(
            f"loaded classifier checkpoint: {checkpoint} "
            f"classes={self._classifier.classes}"
        )
        return self._classifier

    async def _onFrame(self, streamer: iStreamer, frame: ndarray):
        if streamer is not self._currentStreamer: return

        self._classifyScreens(frame)

        height, width, _ = frame.shape
                
        # frame.data is a view onto shared memory owned by the streamer process.
        # .copy() takes ownership before the slot can be reused by the writer.
        bytesPerLine: int = int(frame.strides[0])
        image: QImage = QImage(
            frame.data, width, height, bytesPerLine,
            QImage.Format.Format_RGB888,
        ).copy()
        self._latestFrame = image
        self._cmdScrSht.setEnabled(image is not None)

        task: Task | None = self._presentationTask
        if task is None or task.done():
            self._presentationTask = createTask(self._presentLatestFrameAsync)
            self._presentationTask.add_done_callback(self._onPresentationDone)

    def _onPresentationDone(self, task: Task) -> None:
        self._presentationTask = None

    async def _presentLatestFrameAsync(self) -> None:
        image: QImage | None = self._latestFrame
        if image is None or image.isNull():
            return
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, self._streamView.present, image)

    async def _onDeviceStreamInitialized(self, device: iSCRCPY):
        trace(f"DEVICE INITIALIZED {device.encode()}")
        self._detector: GameObjectCore = GameObjectCore(device="cpu")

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
    def initializeUI(self, view: type[CanvasBase] = GLCanvas) -> None:
        super().initializeUI()

        streamView: QWidget = view(bg="##1a1a1a")
        streamView.setObjectName(f"{self.OBJECT_NAME}_STREAM")
        streamView.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.addWidget(streamView, stretch=1)
        streamView.setMinimumSize(320, 240)

        self._streamView = streamView
        verbose(
            f"[{self.className()}] PlaybackBase id={self.Id!r} "
            f"class={self.className()} stream={streamView.objectName()!r}"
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
        img: QImage = self._latestFrame
        if img is not None:
            saveDir: str = "D:\\WS\\dataLab\\lordnine\\screenshots\\"
            makedirs(saveDir, exist_ok=True)
            saveFilename: str = f"{monotonic_ns()}.png"
            fileName: str = path.join(saveDir, saveFilename)            
            try:                
                trace(f"saving {fileName}")            
                img.save(fileName)

            except Exception as ex:
                error(f"Failed to save {fileName}...")
