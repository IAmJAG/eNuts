# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing.queues import Queue

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from jAGFx.IPC import RelayManager

# ==================================================================================
from ..services.relays.deviceDiscovery import DeviceDiscovery
from ..services.relays.streamer import Streamer
from ..services.relays.tensorServer import TensorServerClient, TensorServerProxy
from ..types.interface.application import iENUTSServices
from ..types.interface.services import iDeviceManager, iStreamer

# ==================================================================================
CLIENT_DEVICE_MANAGER: str = "deviceManager"
CLIENT_TENSOR_SERVER: str ="tensorProcess"
# ==================================================================================

# ==================================================================================
class eNutsServices(iENUTSServices, RelayManager):
    def __init__(self, name = None):        
        super().__init__(name)
        self._deviceStreams: dict[str, Streamer] = dict[str, Streamer]()

    @property
    def deviceManager(self) -> iDeviceManager:
        if CLIENT_DEVICE_MANAGER not in self.clients:
            debug(f"Starting device manager with clientId '{CLIENT_DEVICE_MANAGER}'")
            self._deviceManager = self.start(CLIENT_DEVICE_MANAGER, DeviceDiscovery)

        return self.clients[CLIENT_DEVICE_MANAGER]

    def getStreamer(self, clientId: str, cfg: iSCRCPYConfig | None = None) -> iStreamer: 
        cfg = cfg or SCRCPYConfig()
        lExists = clientId in self.clients
        verbose(
            f"getStreamer id={clientId!r} alreadyInClients={lExists} "
            f"clients={list(self.clients.keys())!r}"
        )

        if clientId not in self.clients:
            tensorServer: TensorServerProxy | None = self.clients.get(CLIENT_TENSOR_SERVER)
            if tensorServer is None:
                tensorServer = self.start(CLIENT_TENSOR_SERVER, TensorServerClient)

            serverQueue: Queue = tensorServer.inQueue

            if clientId not in self.deviceManager.devices:
                raise KeyError(f"Device with clientId '{clientId}' not found in devices")

            verbose(f"getStreamer starting Streamer process id={clientId!r}")
            self._deviceStreams[clientId] = self.start(clientId, Streamer, serverQueue, cfg=cfg)

        return self.clients[clientId]
