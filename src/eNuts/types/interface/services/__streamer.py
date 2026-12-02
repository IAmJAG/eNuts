# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from jAGFx.types.interface.communication.proxy import iProxy


# ==================================================================================
@runtime_checkable
class iStreamer(iProxy, Protocol): 
    @property
    def isRunning(self) -> bool: ...

    def start(self) -> None: ...
    