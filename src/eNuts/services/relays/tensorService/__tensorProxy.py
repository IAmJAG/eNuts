# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from jAGFx.IPC.message import Error
from jAGFx.IPC.relay import Proxy, setProxyHandler

# ==================================================================================
from ....types.interface.services import iTensorServerProxy


# ==================================================================================
class TensorServerProxy(iTensorServerProxy, Proxy):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ):    
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)
        setProxyHandler(clientId, Error, self._error)

# region [MESSAGE HANDLERS]
    async def _error(self, message: Error) -> bool:
        payload = message.payload
        error(f"[{self.clientId}] remote Error", err=payload)
        self.raiseEvent("ERROR", self.clientId, payload)
        return True
# endregion
