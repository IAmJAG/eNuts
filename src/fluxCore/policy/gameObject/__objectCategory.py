# ==================================================================================
from __future__ import annotations

from dataclasses import dataclass


# ==================================================================================
@dataclass(frozen=True)
class ObjectCategory:
    categoryId: str
    name: str
    parentId: str | None = None
    description: str = ''
    aliases: tuple[str, ...] = ()
