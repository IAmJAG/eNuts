# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio.queues import Queue as asyncQueue
from asyncio.queues import QueueEmpty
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
from utilities.pyav import createCodecContext

# ====================================================================================================
from ...serviceMessasges.streamer import DeviceStreamInitialized
from ...serviceMessasges.tensor import FinishedDecoding
from .__tensorProxy import TensorServerProxy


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
        self._slotQueue: asyncQueue = asyncQueue()
        MESSAGE_HANDLER_MAP[DeviceStreamInitialized] = self._deviceStreamInitialized
        MESSAGE_HANDLER_MAP[SlotUpdated] = self._slotUpdated
        MESSAGE_HANDLER_MAP[SlotStateChanged] = self._slotStateChanged

        self._codec: str = 'h264'
        self._ndarrayManagers: dict[str, NDArrayCacheManager] = {}
        debug("EXIT")

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    #region [MESSAGE HANDLERS]
    async def _deviceStreamInitialized(self, message: iMessage):
        device: iSCRCPY = message.payload        
        trace(f"Decoder for {message.ownerId} {device.codecId} codec initialized")
        self._codec = self._codec
        await self.dispatch(message)
        createTask(self._slotProcess, deviceId=message.ownerId)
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

    async def pushSlot(self, slot: iSharedMemorySlot):
        await self._slotQueue.put(slot)

    async def _slotProcess(self, deviceId: str):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        slotQueue: asyncQueue = self._slotQueue
        memManager: iSharedMemoryManager = NDArrayCacheManager(
            deviceId, 8, 1024, 0.05, 10, 0.8, self.dispatch
        )
        self._ndarrayManagers[deviceId] = memManager
        decoder: VideoCodecContext = createCodecContext(self._codec, False)

        async def _writeImage(slot: iSharedMemorySlot):        
            if slot is not None:
                verbose(f"Processing slot: {slot.name}")
                slot.state = eSharedMemoryState.WRITING
                smName: str = slot.name
                length: int = slot.length
                try:
                    sm: SharedMemory = SharedMemory(smName, create=False)
                    imagePacket: iImagePacket = ImagePacket[ndarray]()
                    imagePacket.fromBytes(sm.buf[:length])
                    img: ndarray = imagePacket.decode(decoder)
                    return await memManager.write(img)

                except Exception as ex:
                    error("Failed Image Packet", ex)
                    raise

        try:
            while not isShuttingdown():                
                msg: SlotUpdated = await slotQueue.get()
                slot: iSharedMemorySlot = msg.slot                
                try:
                    nslot: iSharedMemorySlot = await _writeImage(slot)
                    trace(f"STATE: {slot.state}, {slot.name}/{nslot.name}")

                finally:
                    fd: FinishedDecoding = FinishedDecoding(smName=slot.name, ownerId=msg.ownerId)
                    await self.dispatch(fd)
                                

        except Exception as ex:
            error("Failed slot process", ex)
            raise
                        
        finally:
            while True:
                try:
                    await slotQueue.get_nowait()

                except QueueEmpty:
                    break
    
            
# ====================================================================================================
__all__ = ["TensorServerClient"]
