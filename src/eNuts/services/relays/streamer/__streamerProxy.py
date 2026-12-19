# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing import Process, Queue
from multiprocessing.shared_memory import SharedMemory
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from adbutils import AdbDevice

# ====================================================================================================
from numpy import ndarray
from PySide6.QtGui import QImage

# ====================================================================================================
from fluxCore.action.android import AndroidAction
from fluxCore.device import SCRCPY
from fluxCore.types.interface.device import iSCRCPY
from jAGFx.IPC.cache.messages import SlotStateChanged, SlotUpdated
from jAGFx.IPC.message import Error
from jAGFx.IPC.relay import Proxy, setProxyHandler
from jAGFx.types import eSharedMemoryState
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot
from utilities.asyncADB import ADBDevice

# ====================================================================================================
from ....types.interface.services import iStreamer
from ...serviceMessasges.streamer import (
    DeviceStreamInitialized,
    DeviceStreamStarted,
    DeviceStreamStopped,
    InputEvent,
    RecordingControlAck,
)
from ...serviceMessasges.tensor import FinishedDecoding


# ====================================================================================================
class StreamerProxy(iStreamer, Proxy, SCRCPY):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue,
    ):
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)
        SCRCPY.__init__(self, serial=clientId)

        self._device: AdbDevice = createTask(ADBDevice, clientId)

        setProxyHandler(clientId, Error, self._error)
        setProxyHandler(clientId, DeviceStreamInitialized, self._deviceStreamInitialized)
        setProxyHandler(clientId, DeviceStreamStarted, self._deviceStreamStarted)
        setProxyHandler(clientId, DeviceStreamStopped, self._deviceStreamStopped)
        setProxyHandler(clientId, FinishedDecoding, self._finishDecoding)
        setProxyHandler(clientId, SlotUpdated, self._slotUpdated)
        setProxyHandler(clientId, RecordingControlAck, self._recordingControlAck)

    @property
    def device(self) -> AdbDevice:
        return self._device

    # region [MESSAGE HANDLERS]
    async def _error(self, message: Error) -> bool:
        # Payload is ErrorPayload (picklable), not a live Exception.
        payload = message.payload
        error(f"[{self.clientId}] remote Error", err=payload)
        self.raiseEvent("ERROR", self.clientId, payload)
        return True

    async def _deviceStreamInitialized(self, message: DeviceStreamInitialized):
        device: iSCRCPY = message.payload
        self.update(device)
        self.raiseEvent("DEVICE_STREAM_INITIALIZED", self)

        # ECHO
        message.payload = "ECHO"
        await self.dispatch(message)
        return True

    async def _deviceStreamStarted(self, message: DeviceStreamStarted):
        debug(f"[{self.clientId}] Device stream started")
        self.raiseEvent("STREAM_STARTED", message.payload)
        return True

    async def _deviceStreamStopped(self, message: DeviceStreamStopped):
        debug(f"[{self.clientId}] Device stream stopped")
        self.raiseEvent("STREAM_STOPPED", message.payload)
        return True

    async def _finishDecoding(self, message: FinishedDecoding):
        debug(f"[{self.clientId}] {message.SharedMemoryName} Decoded".upper())
        await self.dispatch(message)
        return True

    async def _slotUpdated(self, message: SlotUpdated):
        slot: iSharedMemorySlot = message.slot

        try:
            # View onto SHM only; QImage.copy() takes ownership before slot ack.
            frame: ndarray = slot.read()
            if frame.ndim != 3 or frame.shape[2] != 3:
                raise ValueError(f"Unsupported decoded frame shape: {frame.shape}")

            height, width, _ = frame.shape
            bytesPerLine: int = int(frame.strides[0])
            image: QImage = QImage(
                frame.data,
                width,
                height,
                bytesPerLine,
                QImage.Format.Format_RGB888,
            ).copy()

            self.raiseEvent("FRAME", self, image)

        finally:
            slot.state = eSharedMemoryState.READY
            await self.dispatch(
                SlotStateChanged(slot=slot, ownerId=message.ownerId)
            )

        return True
    # endregion

    async def _recordingControlAck(self, message: RecordingControlAck) -> bool:
        """Handle a RecordingControlAck message: raise event for UI subscribers."""
        self.raiseEvent("RECORDING_CONTROL_ACK", message)
        return True

    # region [INPUT DISPATCH]
    async def dispatchInputEvent(self, action: AndroidAction, inputTimestampNs: int) -> None:
        """Dispatch an input action to the Streamer process for execution.

        The action is wrapped in an InputEvent message and sent via the
        existing control-channel IPC path. The Streamer will execute the
        action against its control socket and forward the event to Tensor
        for recording.

        inputTimestampNs is the source UI event time captured at the KG
        Recorder event handler. It is preserved in the InputEvent envelope
        and is distinct from Message.timestamp (transport time).
        """
        if not self.isActive:
            raise RuntimeError(f"StreamerProxy {self.clientId} is not active")

        message = InputEvent(
            action=action,
            inputTimestampNs=inputTimestampNs,
            ownerId=self.clientId,
        )
        await self.dispatch(message)

    # endregion
