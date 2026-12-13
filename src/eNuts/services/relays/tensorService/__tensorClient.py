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
from jAGFx.IPC.buffer.messages import SlotStateChanged, SlotUpdated
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Client
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot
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
        MESSAGE_HANDLER_MAP[SlotUpdated] = self._SlotUpdated
        self._decoder: VideoCodecContext | None = None
        debug("EXIT")

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    #region [MESSAGE HANDLERS]
    async def _deviceStreamInitialized(self, message: iMessage):
        device: iSCRCPY = message.payload
        self._decoder = createCodecContext(device.codecId, False)
        trace(f"Decoder for {message.ownerId} {device.codecId} codec initialized")
        await self.dispatch(message)
        createTask(self._slotProcess)
        return True

    async def _SlotUpdated(self, message: SlotUpdated):
        await self.pushSlot(message)
        return True

    async def _handshake(self, message: iMessage):
        await super()._handshake(message)        
        return True
    #endregion

    async def _slotProcess(self):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        slotQueue: asyncQueue = self._slotQueue
        decoder: VideoCodecContext = self._decoder
        try:
            while not isShuttingdown():                
                msg: SlotUpdated = await slotQueue.get()
                slot: iSharedMemorySlot = msg.slot                    
                if slot is not None:
                    verbose(f"Processing slot: {slot.name}")
                    smName: str = slot.name
                    length: int = slot.length
                    try:
                        sm: SharedMemory = SharedMemory(smName, create=False)
                        imagePacket: iImagePacket = ImagePacket[ndarray]()
                        imagePacket.fromBytes(sm.buf[:length])
                        img: ndarray = imagePacket.decode(decoder)
                        if img is not None:
                            trace(f"IMAGE SHAPE: {img.shape}")
                            cvImage = cv.cvtColor(img, cv.COLOR_RGB2BGR)
                            cv.imshow("eNuts - Decoded Frame", cvImage)
                            cv.waitKey(1)

                        verbose(
                            f"PACKET RECEIVED isConfig: {imagePacket.isConfig}; isKeyFrame: {imagePacket.isKeyFrame}; "
                        )

                    except Exception as ex:
                        error("Failed Image Packet", ex)
                        raise

                    finally:
                        fd: FinishedDecoding = FinishedDecoding(smName=smName, ownerId=msg.ownerId)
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


    async def pushSlot(self, slot: iSharedMemorySlot):
        await self._slotQueue.put(slot)
            
# ====================================================================================================
__all__ = ["TensorServerClient"]
