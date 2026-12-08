# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from jAGFx.types.interface.communication import iRelayManager

# ==================================================================================
from ..services import iDeviceManager, iStreamer


# ==================================================================================
@runtime_checkable
class iENUTSServices(iRelayManager, Protocol):
    @property
    def deviceManager(self) -> iDeviceManager: ...
    def getStreamer(self, clientId: str, cfg: iSCRCPYConfig) -> iStreamer: ...