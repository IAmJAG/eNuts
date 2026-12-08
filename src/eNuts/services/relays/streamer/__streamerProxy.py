# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from adbutils import AdbDevice

# ==================================================================================
from jAGFx.IPC.relay import Proxy
from utilities.asyncADB import ADBDevice

# ==================================================================================
from ....types.interface.services import iStreamer


# ==================================================================================
class StreamerProxy(iStreamer, Proxy):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue,
    ):
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)
        self._device: AdbDevice = createTask(ADBDevice, clientId)

    @property
    def device(self) -> AdbDevice:
        return self._device
    
    # region [MESSAGE HANDLERS]    
    # endregion
