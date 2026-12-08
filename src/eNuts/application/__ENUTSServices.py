# ==================================================================================
from __future__ import annotations

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from jAGFx.IPC import RelayManager

# ==================================================================================
from ..services.relays.deviceDiscovery import DeviceDiscovery
from ..services.relays.streamer import Streamer
from ..types.interface.application import iENUTSServices
from ..types.interface.services import iDeviceManager, iStreamer

# ==================================================================================
DEVICE_MANAGER_CLIENT_ID: str = "deviceManager"
# ==================================================================================

# ==================================================================================
class eNutsServices(iENUTSServices, RelayManager):
    def __init__(self, name = None):        
        super().__init__(name)
        self._deviceStreams: dict[str, Streamer] = dict[str, Streamer]()

    @property
    def deviceManager(self) -> iDeviceManager:
        if DEVICE_MANAGER_CLIENT_ID not in self.clients:
            debug(f"Starting device manager with clientId '{DEVICE_MANAGER_CLIENT_ID}'")
            self._deviceManager = self.start(DEVICE_MANAGER_CLIENT_ID, DeviceDiscovery)

        return self.clients[DEVICE_MANAGER_CLIENT_ID]

    def getStreamer(self, clientId: str, cfg: iSCRCPYConfig | None = None) -> iStreamer: 
        cfg = cfg or SCRCPYConfig()
        if clientId not in self.clients:
            if clientId not in self.deviceManager.devices:
                raise KeyError(f"Device with clientId '{clientId}' not found in devices")
            self._deviceStreams[clientId] = self.start(clientId, Streamer, cfg=cfg)
        
        return self.clients[clientId]
