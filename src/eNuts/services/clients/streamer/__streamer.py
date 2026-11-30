# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process

# ==================================================================================
from jAGFx.IPC.client import Client
from jAGFx.types.interface.communication.client import iClient
from jAGFx.types.interface.communication.messages import iMessage

# ==================================================================================
from ....types.interface.services import iServiceManager


# ==================================================================================
class Streamer(iServiceManager, Client):
    STREAMER_CLIENTS: dict[str, iClient]
    def __init__(self, clientId: str, process: Process):
            Client.__init__(self, clientId=clientId, process=process)

    async def processMessage(self, msg: iMessage, handled: bool = False):        
        if handled: return
        await Client.processMessage(self, message=msg, handled=handled)

    