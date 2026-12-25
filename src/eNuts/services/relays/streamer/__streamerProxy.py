# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing import Process, Queue
from multiprocessing.shared_memory import SharedMemory
from multiprocessing.synchronize import Event as syncEvent

from numpy import frombuffer, ndarray, uint8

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
            slot.state = eSharedMemoryState.READY
            await self.dispatch(SlotStateChanged(slot=slot, ownerId=message.ownerId))
            raise

        # Schedule frame processing as a background task so this handler returns
        # immediately and the proxy can keep up with incoming SlotUpdated messages.
        # The slot stays allocated (not READY) until the copy completes, so the
        # writer cannot overwrite data we haven't consumed yet.
        createTask(self._process_frame, slot, payload, message.ownerId)

        return True

    async def _process_frame(self, slot: iSharedMemorySlot, payload, ownerId: str):
        """Copy the frame out of shared memory, release the slot, then deliver FRAME.

        The copy happens in a background task so the proxy's message loop is never
        blocked. The slot is released as soon as we own a private copy, freeing the
        writer without delaying FRAME delivery.
        """
        try:
            if isinstance(payload, ndarray):
                frame: ndarray = payload.copy()
            else:
                frame = self._imageBytesToFrame(payload)

            # Release the slot now that we own a private copy. The writer is free
            # to reuse it; FRAME delivery no longer gates slot reuse.
            slot.state = eSharedMemoryState.READY
            await self.dispatch(SlotStateChanged(slot=slot, ownerId=ownerId))

            # Deliver FRAME from the background task — blocking here only delays
            # the task, not the proxy's message loop.
            self.raiseEvent("FRAME", self, frame)
        except Exception:
            # Always release the slot so the writer is never stranded.
            try:
                slot.state = eSharedMemoryState.READY
                await self.dispatch(SlotStateChanged(slot=slot, ownerId=ownerId))
            except Exception:
                pass
            raise

    def _imageBytesToFrame(self, imageBytes: bytes) -> ndarray:
        """Convert raw RGB bytes read from shared memory into an owned ndarray."""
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