# ==================================================================================
from __future__ import annotations

from typing import Protocol

from .__objectCategory import iObjectCategory


# ==================================================================================
class iObjectTaxonomy(Protocol):
    def addCategory(self, category: iObjectCategory) -> None: ...

    def getCategory(self, categoryId: str) -> iObjectCategory | None: ...

    def contains(self, categoryId: str) -> bool: ...

    def getCategories(self) -> tuple[iObjectCategory, ...]: ...

    def getPath(self, categoryId: str) -> tuple[str, ...]: ...
