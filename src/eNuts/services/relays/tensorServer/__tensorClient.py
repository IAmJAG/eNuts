# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from jAGFx.IPC.relay import Client
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy

# ====================================================================================================
from .__tensorProxy import TensorServerProxy


# ====================================================================================================
class TensorServerClient(Client):
    def __init__(
        self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue,
        tensorServerQueue: Queue
    ):
        debug("ENTER")
        Client.__init__(
            self, clientId=clientId, shutdownEvent=shutdownEvent,
            inQueue=inQueue, outQueue=outQueue
        )
        self._tensorServerQueue: Queue = tensorServerQueue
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
        # handshake echo marks the first message roundtrip, this can be use to stablish the client logic
        trace("Handshake ECHO recieved")
        return True
    #endregion
            
# ====================================================================================================
__all__ = ["TensorServerClient"]
