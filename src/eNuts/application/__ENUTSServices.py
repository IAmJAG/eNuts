# ==================================================================================
from __future__ import annotations

# ==================================================================================
from jAGFx.IPC import RelayManager

# ==================================================================================
from ..services.proxies.deviceManager import (
    DeviceManager,
    deviceDiscovery,
    deviceMessageHandler,
)
from ..services.proxies.streamer import Streamer, streamerMessageHandler, streamStarter
from ..types.interface.application import iENUTSServices
from ..types.interface.services import iDeviceManager

# ==================================================================================
DEVICE_MANAGER_CLIENT_ID: str = "deviceManager"
# ==================================================================================

# ==================================================================================
class eNutsServices(iENUTSServices, RelayManager):
    def __init__(self, name = None):        
        super().__init__(name)
        self._deviceStreams: dict[str, Streamer]

    def getStreamer(self, clientId: str) -> Streamer:
        if clientId not in self.clients:
            if clientId not in self.deviceManager.devices:
                raise ValueError(f"Device with clientId '{clientId}' not found in devices")

            streamStarter.__name__ = f"{clientId}"
            self._deviceStreams[clientId] = self.start(
                worker=streamStarter,
                proxyType=Streamer,
                clientId=clientId,
                handler=streamerMessageHandler,
            )
        
        return self.clients[clientId]

    @property
    def deviceManager(self) -> iDeviceManager:
        if DEVICE_MANAGER_CLIENT_ID not in self.proxies:
            trace(f"Starting device manager with clientId '{DEVICE_MANAGER_CLIENT_ID}'")
            self._deviceManager = self.start(
                worker=deviceDiscovery,
                proxyType=DeviceManager,
                clientId=DEVICE_MANAGER_CLIENT_ID,
                handler=deviceMessageHandler,
            )

        return self.clients[DEVICE_MANAGER_CLIENT_ID]
    
    @property
    def streamers(self) -> set[Streamer]:
        return set(self._deviceProxies.values())

        