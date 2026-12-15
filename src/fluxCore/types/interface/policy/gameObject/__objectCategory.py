# ==================================================================================
from __future__ import annotations

from typing import Protocol


# ==================================================================================
class iObjectCategory(Protocol):
    categoryId: str
    name: str
    parentId: str | None
    description: str
    aliases: tuple[str, ...]
