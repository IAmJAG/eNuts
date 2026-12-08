# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import Task
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from adbutils import AdbConnection, AdbDevice

from fluxCore.configurations.scrcpy import SCRCPYConfig

# ====================================================================================================
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from jAGFx.IPC.message import Handshake
from jAGFx.IPC.relay import Client
from jAGFx.types.interface.communication.relay import iClient, iProxy
from utilities.asyncADB import ADBDevice

# ====================================================================================================
from .__exceptions import DeviceUnavailableException, SCRCPYServerDepoymentException
from .__scrcpyUtils import deployServer
from .__streamerProxy import StreamerProxy


# ====================================================================================================
class Streamer(Client):
    def __init__(
        self, clientId: str, shutdownEvent: syncEvent, 
        inQueue: Queue, outQueue: Queue, cfg: iSCRCPYConfig | None = None
    ):
        debug("ENTER")
        Client.__init__(self, clientId, shutdownEvent, inQueue, outQueue)
        self._options: iSCRCPYConfig = cfg or SCRCPYConfig()
        debug("EXIT")

    @classmethod
    def createProxy(
        cls, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue, *args, **kwargs
    ) -> iProxy:
        return StreamerProxy(clientId, process, shutdownEvent, outQueue, inQueue)
    
    #region [SCRCPY]
    async def _initialize(self):        
        device: AdbDevice = await ADBDevice(self.clientId)
        if device is None:
            raise DeviceUnavailableException(self.clientId)

        cfg: iSCRCPYConfig = self._options
        tunnelForward = bool(cfg.tunnelForward)
        wantControl = bool(cfg.control)

        streamServer: AdbConnection = await deployServer(device, cfg, 3000)
        if streamServer is None:
            trace(f"Stream server failed {self.clientId}")
            self.raiseEvent("ERROR", SCRCPYServerDepoymentException(device.serial))

        trace(f"Initialize Streamer {self.clientId}")

    #endregion

    #region [MESSAGE HANDLERS]
    async def _handshake(self, message: Handshake):        
        hsTask: Task = createTask(super()._handshake, message)
        try:
            await self._initialize()
            return await hsTask
        
        except Exception as ex:  # noqa: BLE001
            error("Failed to initialzie SCRCPY", ex)

        
    #endregion
    
# ====================================================================================================
__all__ = ["Streamer"]
