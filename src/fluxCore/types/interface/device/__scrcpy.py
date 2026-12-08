# ==================================================================================
# src/fluxCore/types/interface/__scrcpy.py
# ==================================================================================
from typing import Protocol, runtime_checkable

# ==================================================================================
from . import iDevice


# ==================================================================================
@runtime_checkable
class iSCRCPY(iDevice, Protocol):
    @property
    def codecId(self) -> str: ...
    @property
    def manufacturer(self) -> str: ...
    @property
    def model(self) -> str: ...

    def update(
        self, 
        name: str | None = None, width: int | None = None, height: int | None = None,
        codecId: str | None = None, manufacturer: str | None = None,
        model: str | None = None
    ): ...