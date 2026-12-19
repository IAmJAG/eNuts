# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio.queues import Queue as asyncQueue
from asyncio import to_thread
from json import dumps
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.shared_memory import SharedMemory
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
import cv2 as cv
from av import VideoCodecContext
from numpy import ndarray

# ====================================================================================================
from fluxCore.action.android import AndroidAction
from fluxCore.packets import ImagePacket
from fluxCore.types.interface.device import iSCRCPY
from fluxCore.types.interface.packets import iImagePacket
from jAGFx.IPC.cache.cacheNDArray import NDArrayCacheManager, NDArrayCacheSlot
from jAGFx.IPC.cache.messages import SlotStateChanged, SlotUpdated
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Client
from jAGFx.types import eSharedMemoryState
from jAGFx.types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy
from jAGFx.logging import debug
from utilities.pyav import createCodecContext

# ====================================================================================================
from ...serviceMessasges.streamer import DeviceStreamInitialized, InputEvent, RecordingControl, RecordingControlAck
from ...serviceMessasges.tensor import FinishedDecoding
from .__tensorProxy import TensorServerProxy
from ...recorder import KGRecorderService, eKGRecordingSessionState


# ====================================================================================================
class TensorServerClient(Client):
    def __init__(
        self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue
    ):
        debug("ENTER")
        Client.__init__(
            self, clientId=clientId, shutdownEvent=shutdownEvent,
            inQueue=inQueue, outQueue=outQueue
        )
        self._slotQueues: dict[str, asyncQueue] = {}
        MESSAGE_HANDLER_MAP[DeviceStreamInitialized] = self._deviceStreamInitialized
        MESSAGE_HANDLER_MAP[SlotUpdated] = self._slotUpdated
        MESSAGE_HANDLER_MAP[SlotStateChanged] = self._slotStateChanged
        MESSAGE_HANDLER_MAP[InputEvent] = self._inputEvent
        MESSAGE_HANDLER_MAP[RecordingControl] = self._recordingControl

        self._codecs: dict[str, str] = {}
        self._ndarrayManagers: dict[str, NDArrayCacheManager] = {}
        
        # Recording service for this Tensor client
        self._recorderService = KGRecorderService()
        debug("EXIT")

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    #region [MESSAGE HANDLERS]
    async def _deviceStreamInitialized(self, message: iMessage):
        device: iSCRCPY = message.payload
        deviceId: str = message.ownerId

        if deviceId in self._slotQueues:
            raise RuntimeError(f"Stream already initialized for device {deviceId}")

        self._codecs[deviceId] = device.codecId
        self._slotQueues[deviceId] = asyncQueue()

        debug(f"Decoder for {deviceId} {device.codecId} codec initialized")
        await self.dispatch(message)
        createTask(self._slotProcess, deviceId=deviceId)
        return True

    async def _slotUpdated(self, message: SlotUpdated):
        await self.pushSlot(message)
        return True

    async def _handshake(self, message: iMessage):
        await super()._handshake(message)        
        return True
    
    async def _slotStateChanged(self, message: SlotStateChanged):
        slot: iSharedMemorySlot = message.slot

        if slot.state != eSharedMemoryState.READY:
            raise RuntimeError(f"Invalid slot acknowledgement state: {slot.state}")

        manager: NDArrayCacheManager = self._ndarrayManagers.get(message.ownerId)
        if manager is None:
            raise KeyError(f"NDArray manager not found for device {message.ownerId}")

        cachedSlot: iSharedMemorySlot = manager.slots.get(slot.name)
        if cachedSlot is None: raise KeyError(f"NDArray slot not found: {slot.name}")
        cachedSlot.state = eSharedMemoryState.READY
        return True
    #endregion

    async def pushSlot(self, message: SlotUpdated):
        slotQueue: asyncQueue = self._slotQueues.get(message.ownerId)
        if slotQueue is None:
            raise KeyError(f"Slot queue not found for device {message.ownerId}")

        await slotQueue.put(message)

    async def _slotProcess(self, deviceId: str):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        slotQueue: asyncQueue = self._slotQueues.get(deviceId)
        if slotQueue is None:
            raise KeyError(f"Slot queue not found for device {deviceId}")

        codecId: str = self._codecs.get(deviceId)
        if not codecId:
            raise KeyError(f"Codec not found for device {deviceId}")

        memManager: iSharedMemoryManager = NDArrayCacheManager(
            deviceId, 8, 1024, 0.05, 10, 0.8, self.dispatch
        )
        self._ndarrayManagers[deviceId] = memManager
        decoder: VideoCodecContext = createCodecContext(codecId, False)

        async def _writeImage(slot: iSharedMemorySlot):
            if slot is not None:
                verbose(f"Processing slot: {slot.name}")
                slot.state = eSharedMemoryState.WRITING
                sm: SharedMemory = SharedMemory(slot.name, create=False)
                try:
                    imagePacket: iImagePacket = ImagePacket[ndarray]()
                    imagePacket.fromBytes(sm.buf[:slot.length])
                    img: ndarray | None = imagePacket.decode(decoder)
                    if img is None:
                        return None

                    # Only encode for recording when an active session exists.
                    # Skip JPEG encoding entirely when not recording — no CPU wasted.
                    session = self._recorderService.getSession(deviceId)
                    if session is not None and session.state == eKGRecordingSessionState.RECORDING:
                        # Offload CPU-bound JPEG encoding to a thread pool so it
                        # cannot block the Tensor frame-processing event loop.
                        _, frameData = await to_thread(
                            cv.imencode, '.jpg', img, [cv.IMWRITE_JPEG_QUALITY, 85]
                        )
                        frameBytes = frameData.tobytes()

                        nslot = await memManager.write(img)

                        frameSeq = session.meta.frameCount
                        session.enqueueFrame(frameBytes, slot.timestamp, frameSeq)
                    else:
                        nslot = await memManager.write(img)

                    return nslot

                except Exception as ex:
                    error("Failed Image Packet", ex)
                    raise

                finally:
                    sm.close()

        try:
            while not isShuttingdown():
                msg: SlotUpdated = await slotQueue.get()
                if msg.ownerId != deviceId:
                    raise RuntimeError(
                        f"Slot owner mismatch: worker={deviceId}, message={msg.ownerId}"
                    )

                slot: iSharedMemorySlot = msg.slot
                try:
                    nslot: iSharedMemorySlot | None = await _writeImage(slot)
                    if nslot is not None:
                        debug(f"STATE: {slot.state}, {slot.name}/{nslot.name}")

                finally:
                    fd: FinishedDecoding = FinishedDecoding(
                        smName=slot.name, ownerId=deviceId
                    )
                    await self.dispatch(fd)

        except Exception as ex:
            error(f"Failed slot process for device {deviceId}", ex)
            raise

    async def _inputEvent(self, message: InputEvent) -> bool:
        """Handle an InputEvent from Streamer for recording association.

        Validates device ownership and active session, then enqueues the action
        for the recording writer. This handler must be fast and non-blocking.
        """
        deviceId: str = message.ownerId
        action: AndroidAction = message.action

        # Validate device ownership - ensure this Tensor client owns the device stream
        if deviceId not in self._slotQueues:
            # No active stream for this device; ignore
            debug(f"InputEvent received for unknown device {deviceId}, ignoring")
            return True

        # Check if there's an active recording session for this device
        session = self._recorderService.getSession(deviceId)
        if session is None or session.state != eKGRecordingSessionState.RECORDING:
            # No active recording session; ignore (or could buffer based on policy)
            debug(f"InputEvent for device {deviceId} but no active recording session")
            return True

        # Enqueue action with message timestamp
        timestampNs = message.timestamp
        success = session.enqueueAction(action, timestampNs)
        if not success:
            warning(f"Failed to enqueue action for session {session.sessionId}")

        return True

    async def _recordingControl(self, message: RecordingControl) -> bool:
        """Handle a RecordingControl message: start/stop/abort recording session."""
        deviceId: str = message.deviceId
        command = message.command
        success: bool = False
        errorMessage: str | None = None

        try:
            if command == RecordingControl.Command.START:
                # Start recording session for this device
                width = message.width or (self._ndarrayManagers.get(deviceId).width if self._ndarrayManagers.get(deviceId) else 0)
                height = message.height or (self._ndarrayManagers.get(deviceId).height if self._ndarrayManagers.get(deviceId) else 0)
                
                if width <= 0 or height <= 0:
                    width = 1920
                    height = 1080
                
                session = await self._recorderService.startSession(deviceId, self.clientId, width, height)
                if session:
                    success = True
                    verbose(f"Started recording session {session.sessionId} for device {deviceId}")
                else:
                    errorMessage = "Failed to start recording session"
                    warning(f"Failed to start recording session for device {deviceId}")

            elif command == RecordingControl.Command.STOP:
                # Stop recording session for this device
                success = await self._recorderService.stopSession(deviceId)
                if success:
                    verbose(f"Stopped recording session for device {deviceId}")
                else:
                    errorMessage = "Failed to stop recording session"
                    warning(f"Failed to stop recording session for device {deviceId}")

            elif command == RecordingControl.Command.ABORT:
                # Abort recording session for this device
                success = self._recorderService.abortSession(deviceId)
                if success:
                    verbose(f"Aborted recording session for device {deviceId}")
                else:
                    errorMessage = "Failed to abort recording session"
                    warning(f"Failed to abort recording session for device {deviceId}")
        except Exception as ex:
            errorMessage = str(ex)
            error(f"RecordingControl {command.value} exception for device {deviceId}", ex)

        # Send acknowledgement back to UI via Streamer
        ack = RecordingControlAck(
            command=command,
            success=success,
            deviceId=deviceId,
            correlationId=message.correlationId,
            errorMessage=errorMessage,
        )
        await self.dispatch(ack)
        return True
    
# ====================================================================================================
__all__ = ["TensorServerClient"]
