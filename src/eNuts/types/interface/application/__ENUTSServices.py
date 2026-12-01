# ==================================================================================
from __future__ import annotations

from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.IPC import ProcessHost
from jAGFx.types.interface.communication import iProcessHost
from jAGFx.types.interface.communication.client import iClient

# ==================================================================================
from ..services import iDeviceManager, iStreamer


# ==================================================================================
class iENUTSServices(iProcessHost, Protocol):
    def getStreamer(self, clientId: str) -> iClient: ...
    @property
    def deviceManager(self) -> iDeviceManager: ...
    @property
    def streamers(self) -> set[iStreamer]: ...
