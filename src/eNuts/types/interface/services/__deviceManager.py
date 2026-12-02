# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.types.interface.communication.proxy import iProxy


# ==================================================================================
@runtime_checkable
class iDeviceManager(iProxy, Protocol):
    def addDevice(self, device: iDevice): ...
    def removeDevice(self, device: str | iDevice) -> iDevice: ...
    @property
    def devices(self) -> dict[str, iDevice]: ...
    