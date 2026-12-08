# ==================================================================================
from typing import Protocol, runtime_checkable
from uuid import UUID

# ==================================================================================
from jAGFx.types.interface.serializer import iSerializable


# ==================================================================================
@runtime_checkable
class iDevice(iSerializable, Protocol):
    def __init__(self, ident: str | UUID  | None = None) -> None: ...
    @property 
    def id(self) -> str: ...
    @property
    def name(self) -> str | None: ...

    @property
    def width(self) -> int: ...
    @property
    def height(self) -> int: ...

    def updateInfo(self, props: list = []): ...
    def update(self, name: str | None = None, width: int | None = None, height: int | None = None): ...
    