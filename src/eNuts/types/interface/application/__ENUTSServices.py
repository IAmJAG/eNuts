# ==================================================================================
from __future__ import annotations

from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.IPC import ProcessHost
from jAGFx.types.interface.communication import iProcessHost
from jAGFx.types.interface.communication.relay import iProxy

# ==================================================================================
from ..services import iDeviceManager, iStreamer


# ==================================================================================
class iENUTSServices(iProcessHost, Protocol):
    def getStreamer(self, clientId: str) -> iProxy: ...
    @property
    def deviceManager(self) -> iDeviceManager: ...
    @property
    def streamers(self) -> set[iStreamer]: ...
