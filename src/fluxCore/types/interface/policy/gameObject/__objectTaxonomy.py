# ==================================================================================
from __future__ import annotations

from typing import Protocol

from .__objectCategory import iObjectCategory


# ==================================================================================
class iObjectTaxonomy(Protocol):
    def AddCategory(self, category: iObjectCategory) -> None: ...

    def GetCategory(self, categoryId: str) -> iObjectCategory | None: ...

    def Contains(self, categoryId: str) -> bool: ...

    def GetCategories(self) -> tuple[iObjectCategory, ...]: ...

    def GetPath(self, categoryId: str) -> tuple[str, ...]: ...
