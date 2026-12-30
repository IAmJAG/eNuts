# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==========================================================================================
from jAGFx.types.interface.serializer import iSerializable

# ==========================================================================================
from .__menuDefinition import iMenuDefinition


# ====================================================================================================
@runtime_checkable
class iENUTSMenu(iSerializable, Protocol):
    @property
    def pages(self) -> dict[str, iMenuDefinition]: ...
    @property
    def contents(self) -> list[str]: ...
    @property
    def footer(self) -> list[str]: ...
    @property
    def icons(self) -> list[str]: ...
