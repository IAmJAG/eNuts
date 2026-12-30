# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Protocol, Type, runtime_checkable

# ==========================================================================================
from jAGFx.types.interface.serializer import iSerializable


# ==========================================================================================
@runtime_checkable
class iMenuDefinition(iSerializable, Protocol):
    @property 
    def menu(self) -> list[str]: ...
    @property
    def title(self) -> str: ...
    @property
    def description(self) -> str: ...
    @property
    def icon(self) -> str: ...
    @property
    def type(self) -> Type: ...
    @property
    def commandBar(self) -> bool: ...
    @property
    def key(self) -> str: ...