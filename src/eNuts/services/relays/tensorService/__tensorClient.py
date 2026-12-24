# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio.queues import Queue as asyncQueue
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.shared_memory import SharedMemory
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from av import VideoCodecContext
from numpy import array_equal, ndarray
from torch import Tensor
from torch import device as torchDevice
from torch import from_numpy as fromNumpy

# ====================================================================================================
from fluxCore.packets import ImagePacket
from fluxCore.policy.gameObject import GameObjectCore
from fluxCore.policy.transformers import letterBox
from fluxCore.types.interface.device import iSCRCPY
from fluxCore.types.interface.packets import iImagePacket
from jAGFx.IPC.cache.cacheNDArray import NDArrayCacheManager
from jAGFx.IPC.cache.messages import SlotStateChanged, SlotUpdated
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Client
from jAGFx.logging import debug
from jAGFx.types import eSharedMemoryState
from jAGFx.types.interface.communication.buffer import (
    iSharedMemoryManager,
    iSharedMemorySlot,
)
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy
from utilities.pyav import createCodecContext

# ====================================================================================================
from ...serviceMessasges.streamer import DeviceStreamInitialized, InputEvent
from ...serviceMessasges.tensor import FinishedDecoding
from .__tensorProxy import TensorServerProxy


# ====================================================================================================
class TensorServerClient(Client):
    def __init__(
        self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue
    ):
        debug("ENTER")
        Client.__init__(
            self,
            clientId=clientId,
            shutdownEvent=shutdownEvent,
            inQueue=inQueue,
            outQueue=outQueue,
        )
        self._slotQueues: dict[str, asyncQueue] = {}
        MESSAGE_HANDLER_MAP[DeviceStreamInitialized] = self._deviceStreamInitialized
        MESSAGE_HANDLER_MAP[SlotUpdated] = self._slotUpdated
        MESSAGE_HANDLER_MAP[SlotStateChanged] = self._slotStateChanged
        MESSAGE_HANDLER_MAP[InputEvent] = self._inputEvent

        self._codecs: dict[str, str] = {}
        self._ndarrayManagers: dict[str, NDArrayCacheManager] = {}
        self._detector: GameObjectCore = GameObjectCore(device="cuda:0")
        debug("EXIT")

    @classmethod
    def createProxy(
        cls,
        clientId: str, process: Process, 
        shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue,
    ) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    # region [MESSAGE HANDLERS]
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

        manager: NDArrayCacheManager = self._ndarrayManagers.get(message.ownerId, None)
        if manager is None:
            raise KeyError(f"NDArray manager not found for device {message.ownerId}")

        cachedSlot: iSharedMemorySlot = manager.slots.get(slot.name)
        if cachedSlot is None:
            raise KeyError(f"NDArray slot not found: {slot.name}")
        cachedSlot.state = eSharedMemoryState.READY
        return True

    async def _inputEvent(self, message: InputEvent) -> bool:        
        return True

    # endregion

    async def pushSlot(self, message: SlotUpdated):
        slotQueue: asyncQueue = self._slotQueues.get(message.ownerId)
        if slotQueue is None:
            raise KeyError(f"Slot queue not found for device {message.ownerId}")

        await slotQueue.put(message)

    async def _getDecoder(self, deviceId: str, GPUReady=False) -> VideoCodecContext:
        codecId: str = self._codecs.get(deviceId)
        if not codecId: raise KeyError(f"Codec not found for device {deviceId}")
        return createCodecContext(codecId, GPUReady)

    async def _slotProcess(self, deviceId: str):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        slotQueue: asyncQueue = self._slotQueues.get(deviceId)
        if slotQueue is None:
            raise KeyError(f"Slot queue not found for device {deviceId}")

        memManager: iSharedMemoryManager = NDArrayCacheManager(
            deviceId, 8, 1024, 0.05, 10, 0.8, self.dispatch
        )
        self._ndarrayManagers[deviceId] = memManager
        decoder: VideoCodecContext = await self._getDecoder(deviceId, False)
        detector: GameObjectCore = self._detector
        device: torchDevice = torchDevice("cuda:0")

        async def _extractImage(slot: iSharedMemorySlot):
            if slot is not None:
                verbose(f"Processing slot: {slot.name}")
                slot.state = eSharedMemoryState.WRITING
                sm: SharedMemory = SharedMemory(slot.name, create=False)
                try:
                    imagePacket: iImagePacket = ImagePacket[ndarray]()
                    imagePacket.fromBytes(sm.buf[: slot.length])
                    img: ndarray | None = imagePacket.decode(decoder)
                    if img is None:
                        return None

                    # Preserve the decoded pixels.
                    original: ndarray = img.copy()

                    image: Tensor = fromNumpy(img[:, :, ::-1].copy())
                    image = image.permute(2, 0, 1).unsqueeze(0).to(device)

                    batch: Tensor = letterBox(
                        image,
                        targetWidth=640,
                        targetHeight=384,
                    )

                    prediction = detector.infer(batch)

                    # Check whether inference affected the decoded image.
                    if not array_equal(img, original):
                        error("Decoded image changed during inference")

                    nslot = await memManager.write(original)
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
                    nslot: iSharedMemorySlot | None = await _extractImage(slot)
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

# ====================================================================================================
__all__ = ["TensorServerClient"]
