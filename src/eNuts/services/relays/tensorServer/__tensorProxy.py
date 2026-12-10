# ==================================================================================
from __future__ import annotations

# ==================================================================================
from json import dumps
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from jAGFx.IPC.relay import Proxy
from jAGFx.types.interface.communication.buffer import iSharedMemorySlot

# ==================================================================================
from ....types.interface.services import iTensorServerProxy
from ..streamer.messages import StreamPacketInfo


# ==================================================================================
class TensorServerProxy(iTensorServerProxy, Proxy):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ):    
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)

# region [MESSAGE HANDLERS]
    async def _streamPacketInfo(self, message: StreamPacketInfo):
        info: iSharedMemorySlot = message.payload
        trace(f"PACKET INFO RECEIVED: {dumps(info)}")
# endregion
