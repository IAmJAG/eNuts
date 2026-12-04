# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.types.interface.communication import iRelayManager
from jAGFx.types.interface.communication.relay import iProxy

# ==================================================================================
from ..services import iDeviceManager, iStreamer


# ==================================================================================
@runtime_checkable
class iENUTSServices(iRelayManager, Protocol):
    @property
    def deviceManager(self) -> iDeviceManager: ...
    @property
    def streamers(self) -> set[iStreamer]: ...
