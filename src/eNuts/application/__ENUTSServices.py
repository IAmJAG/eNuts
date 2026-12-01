# ==================================================================================
from __future__ import annotations

# ==================================================================================
from jAGFx.IPC import ProcessHost

# ==================================================================================
from ..services.clients.deviceManager import (
    DeviceManager,
    deviceDiscovery,
    deviceMessageHandler,
)
from ..services.clients.streamer import Streamer, streamerMessageHandler, streamStarter
from ..types.interface.services import iDeviceManager

# ==================================================================================
DEVICE_MANAGER_CLIENT_ID: str = "deviceManager"
# ==================================================================================

# ==================================================================================
class eNutsServices(ProcessHost):
    def __init__(self, name = None):        
        super().__init__(name)
        self._deviceClients: dict[str, Streamer] = dict[str, Streamer]()

    def getStreamer(self, clientId: str) -> Streamer:
        if clientId not in self.clients:
            if clientId not in self.deviceManager.devices:
                raise ValueError(f"Device with clientId '{clientId}' not found in devices")

            streamStarter.__name__ = f"{clientId}"
            self._deviceClients[clientId] = self.start(
                worker=streamStarter,
                clientType=Streamer,
                clientId=clientId,
                handler=streamerMessageHandler,
            )
        
        return self.clients[clientId]

    @property
    def deviceManager(self) -> iDeviceManager:
        if DEVICE_MANAGER_CLIENT_ID not in self.clients:
            trace(f"Starting device manager with clientId '{DEVICE_MANAGER_CLIENT_ID}'")
            self._deviceManager = self.start(
                worker=deviceDiscovery,
                clientType=DeviceManager,
                clientId=DEVICE_MANAGER_CLIENT_ID,
                handler=deviceMessageHandler,
            )

        return self.clients[DEVICE_MANAGER_CLIENT_ID]
    
    @property
    def streamers(self) -> set[Streamer]:
        return set(self._deviceClients.values())

        