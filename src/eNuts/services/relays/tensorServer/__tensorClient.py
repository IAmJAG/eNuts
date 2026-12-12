# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from json import dumps
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from av import VideoCodecContext

# ====================================================================================================
from fluxCore.types.interface.device import iSCRCPY
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Client
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy
from utilities.pyav import createCodecContext

# ====================================================================================================
from ..streamer.messages import DeviceStreamInitialized, StreamPacketInfo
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
        MESSAGE_HANDLER_MAP[StreamPacketInfo] = self._streamPacketInfo
        MESSAGE_HANDLER_MAP[DeviceStreamInitialized] = self._deviceStreamInitialized
        self._decoder: VideoCodecContext | None = None
        debug("EXIT")

    @classmethod
    def createProxy(cls, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    #region [MESSAGE HANDLERS]
    async def _deviceStreamInitialized(self, message: iMessage):
        device: iSCRCPY = message.payload
        self._decoder = createCodecContext(device.codecId, False)
        debug(f"Decoder for {message.ownerId} {device.codecId} codec initialized")
        await self.dispatch(message, False)
        return True

    async def _handshake(self, message: iMessage):
        await super()._handshake(message)
        return True

    async def _streamPacketInfo(self, message: StreamPacketInfo) -> bool:
        info: iSharedMemorySlot = message.payload
        trace(f"PACKET INFO RECEIVED: {dumps(info.encode())}")
        return True
    #endregion
            
# ====================================================================================================
__all__ = ["TensorServerClient"]
