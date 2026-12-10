# ==================================================================================
from __future__ import annotations

# ==================================================================================
from json import dumps
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from jAGFx.IPC.relay import Proxy

# ==================================================================================
from ....types.interface.services import iTensorServerProxy


# ==================================================================================
class TensorServerProxy(iTensorServerProxy, Proxy):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ):    
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)

# region [MESSAGE HANDLERS]
# endregion
