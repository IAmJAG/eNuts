# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, runtime_checkable

# ==========================================================================================
from jAGFx.types.interface.serializer import iSerializable

# ==========================================================================================
from .__menuDeffinition import iMenuDiffinition


# ====================================================================================================
@runtime_checkable
class iENUTSMenu(iSerializable, Protocol):
    @property
    def pages(self) -> dict[str, iMenuDiffinition]: ...
    @property
    def contents(self) -> list[str]: ...
    @property
    def footer(self) -> list[str]: ...
    @property
    def icons(self) -> list[str]: ...
