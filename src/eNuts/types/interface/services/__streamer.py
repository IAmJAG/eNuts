# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from adbutils import AdbDevice

# ==================================================================================
from jAGFx.types.interface.communication.relay import iProxy


# ==================================================================================
@runtime_checkable
class iStreamer(iProxy, Protocol): 
    @property
    def device(self) -> AdbDevice: ...