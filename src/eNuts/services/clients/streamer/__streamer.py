# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from jAGFx.IPC.client import Client
from jAGFx.types import eClientState
from jAGFx.types.interface.communication.client import iClient
from jAGFx.types.interface.communication.messages import iMessage

# ==================================================================================
from ....types.interface.services import iStreamer
from .messages import startDeviceStream


# ==================================================================================
class Streamer(iStreamer, Client):
    STREAMER_CLIENTS: dict[str, iClient]
    def __init__(self, clientId: str, process: Process, outQueue: Queue | None = None):
        Client.__init__(self, clientId=clientId, process=process, outQueue=outQueue)
        self._running: bool = False
        self._deviceId: str = clientId

    async def processMessage(self, msg: iMessage, handled: bool = False):        
        if handled: return        
        await Client.processMessage(self, message=msg, handled=handled)
    
    @property
    def isRunning(self) -> bool: 
        return self.clientState in [eClientState.ACTIVE, eClientState.DORMANT]
    
    @property
    def deviceId(self) -> str:
        return self._deviceId

    def start(self, option: SCRCPYConfig) -> None:
        trace(f"Starting device stream for device [{self.deviceId}]", color="red")
        option = option or SCRCPYConfig()
        startStream: startDeviceStream = startDeviceStream(ownerId=self.deviceId, option=option)
        self.send(startStream)
    