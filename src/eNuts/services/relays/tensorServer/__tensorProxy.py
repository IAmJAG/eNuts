# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Proxy
from jAGFx.types.interface.communication.relay import iProxy


# ==================================================================================
class TensorServerProxy(iProxy, Proxy): # iProxy usually a contract of the custome proxy    
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ):    
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)

# region [MESSAGE HANDLERS]
# endregion
