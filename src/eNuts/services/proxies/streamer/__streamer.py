# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from jAGFx.IPC.relay import Proxy
from jAGFx.types import eProxyState
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy

# ==================================================================================
from ....types.interface.services import iStreamer
from .messages import startDeviceStream


# ==================================================================================
class Streamer(iStreamer, Proxy):
    STREAMER_PROXIES: dict[str, iProxy]
    def __init__(self, clientId: str, process: Process, outQueue: Queue | None = None):
        Proxy.__init__(self, clientId=clientId, process=process, outQueue=outQueue)
        self._running: bool = False
        self._deviceId: str = clientId

    async def processMessage(self, msg: iMessage, handled: bool = False):        
        if handled: return        
        await Proxy.processMessage(self, message=msg, handled=handled)
    
    @property
    def isRunning(self) -> bool: 
        return self.proxyState in [eProxyState.ACTIVE, eProxyState.DORMANT]
    
    @property
    def deviceId(self) -> str:
        return self._deviceId

    def start(self, options: SCRCPYConfig) -> None:
        trace(f"Starting device stream for device [{self.deviceId}]", color="red")
        options = options or SCRCPYConfig()
        startStream: startDeviceStream = startDeviceStream(
            ownerId=self.deviceId, options=options
        )
        self.send(startStream)
    