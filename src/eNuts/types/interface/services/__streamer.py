# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.types.interface.communication.client import iClient


# ==================================================================================
@runtime_checkable
class iStreamer(iClient, Protocol): 
    @property
    def isRunning(self) -> bool: ...

    def start(self) -> None: ...
    