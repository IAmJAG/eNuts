# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from json import dumps
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from jAGFx.IPC.relay import Client
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy

# ====================================================================================================
from ..streamer.messages import StreamPacketInfo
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
        debug("EXIT")

    @classmethod
    def createProxy(
        cls, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ) -> iProxy:
        return TensorServerProxy(clientId, process, shutdownEvent, outQueue, inQueue)

    #region [MESSAGE HANDLERS]
    async def _handshake(self, message: iMessage):
        await super()._handshake(message)
        return True

    async def _streamPacketInfo(self, message: StreamPacketInfo):
        info: iSharedMemorySlot = message.payload
        trace(f"PACKET INFO RECEIVED: {dumps(info)}")

    #endregion
            
# ====================================================================================================
__all__ = ["TensorServerClient"]
