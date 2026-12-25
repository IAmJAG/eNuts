# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing import Process, Queue
from multiprocessing.shared_memory import SharedMemory
from multiprocessing.synchronize import Event as syncEvent

import numpy as np

# ====================================================================================================
from adbutils import AdbDevice

# ====================================================================================================
from numpy import frombuffer, ndarray, uint8

# ====================================================================================================
from fluxCore.action.android import AndroidAction
from fluxCore.device import SCRCPY
from fluxCore.types.interface.device import iSCRCPY
from jAGFx.IPC.cache.messages import SlotStateChanged, SlotUpdated
from jAGFx.IPC.message import Error
from jAGFx.IPC.relay import Proxy, setProxyHandler
from jAGFx.logging import trace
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
)
from ...serviceMessasges.tensor import FinishedDecoding


# ====================================================================================================
class StreamerProxy(iStreamer, Proxy, SCRCPY):
    def __init__(
        self,
        clientId: str,
        process: Process,
        shutdownEvent: syncEvent,
        inQueue: Queue,
        outQueue: Queue,
    ):
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)
        SCRCPY.__init__(self, serial=clientId)

        self._device: AdbDevice = createTask(ADBDevice, clientId)
        self._frameSeq: int = 0

        setProxyHandler(clientId, Error, self._error)
        setProxyHandler(
            clientId, DeviceStreamInitialized, self._deviceStreamInitialized
        )
        setProxyHandler(clientId, DeviceStreamStarted, self._deviceStreamStarted)
        setProxyHandler(clientId, DeviceStreamStopped, self._deviceStreamStopped)
        setProxyHandler(clientId, FinishedDecoding, self._finishDecoding)
        setProxyHandler(clientId, SlotUpdated, self._slotUpdated)
        setProxyHandler(clientId, InputEvent, self._)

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

        # message.payload is slot metadata (name, state, length...) — NOT the frame.
        # The actual image bytes live in shared memory; read them via slot.read().
        # slot.read() returns bytes (BytesCacheSlot) or an ndarray view
        # (NDArrayCacheSlot) onto the shared-memory segment.
        try:
            payload = slot.read()
        except Exception as ex:
            # Release the slot so the writer is not stranded, then surface the error
            slot.state = eSharedMemoryState.READY
            await self.dispatch(SlotStateChanged(slot=slot, ownerId=message.ownerId))
            raise

        # Convert to an owned ndarray copy before releasing the slot, so the
        # writer can reuse the shared memory without corrupting the frame.
        if isinstance(payload, np.ndarray):
            frame: ndarray = payload.copy()
        else:
            frame = self._imageBytesToFrame(payload)

        # ACK the slot BEFORE delivering FRAME to the consumer. The writer is now
        # free to reuse the slot; FRAME delivery no longer gates slot reuse.
        slot.state = eSharedMemoryState.READY
        await self.dispatch(SlotStateChanged(slot=slot, ownerId=message.ownerId))

        self._frameSeq += 1
        self.raiseEvent("FRAME", self, frame, self._frameSeq)

        return True

    def _imageBytesToFrame(self, imageBytes: bytes) -> ndarray:
        """Convert raw RGB bytes read from shared memory into an owned ndarray.

        The bytes come from ``slot.read()`` in this same process. Copying them into
        a new ndarray lets the shared-memory slot be released back to the writer
        without corrupting the frame handed to the consumer.
        """
        width: int = int(self.width or 0)
        height: int = int(self.height or 0)
        if width <= 0 or height <= 0:
            raise ValueError(f"Cannot build frame: invalid dimensions {width}x{height}")
        expected: int = width * height * 3
        if len(imageBytes) != expected:
            raise ValueError(
                f"Image bytes length {len(imageBytes)} does not match "
                f"{width}x{height}x3 = {expected}"
            )
        arr = frombuffer(bytes(imageBytes), dtype=uint8, count=expected).reshape(height, width, 3)
        return arr.copy()

    # endregion

    # region [INPUT DISPATCH]
    async def dispatchInputEvent(
        self, action: AndroidAction, inputTimestampNs: int
    ) -> None:
        if not self.isActive:
            raise RuntimeError(f"StreamerProxy {self.clientId} is not active")

        message = InputEvent(
            action=action,
            inputTimestampNs=inputTimestampNs,
            ownerId=self.clientId,
        )
        await self.dispatch(message)

    # endregion