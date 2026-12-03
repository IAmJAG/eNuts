# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from jAGFx.types.interface.communication.relay import iProxy


# ==================================================================================
@runtime_checkable
class iStreamer(iProxy, Protocol): 
    @property
    def isRunning(self) -> bool: ...

    def start(self, option: iSCRCPYConfig) -> None: ...
    