# ==================================================================================
from __future__ import annotations

from typing import Sequence

from .__objectCategory import ObjectCategory


# ==================================================================================
class ObjectTaxonomy:
    def __init__(self, categories: Sequence[ObjectCategory] | None = None) -> None:
        self._categories: dict[str, ObjectCategory] = {}

        for lCategory in categories or ():
            self.addCategory(lCategory)

    def addCategory(self, category: ObjectCategory) -> None:
        if not category.categoryId:
            raise ValueError('categoryId cannot be empty.')

        if category.categoryId in self._categories:
            raise ValueError(f'Category already exists: {category.categoryId}')

        if category.parentId and category.parentId not in self._categories:
            raise KeyError(f'Parent category not found: {category.parentId}')

        self._categories[category.categoryId] = category

    def getCategory(self, categoryId: str) -> ObjectCategory | None:
        return self._categories.get(categoryId)

    def contains(self, categoryId: str) -> bool:
        return categoryId in self._categories

    def getCategories(self) -> tuple[ObjectCategory, ...]:
        return tuple(self._categories.values())

    def getPath(self, categoryId: str) -> tuple[str, ...]:
        if categoryId not in self._categories:
            raise KeyError(f'Category not found: {categoryId}')

        lPath: list[str] = []
        lCurrentId: str | None = categoryId

        while lCurrentId is not None:
            lCategory = self._categories[lCurrentId]
            lPath.append(lCategory.name)
            lCurrentId = lCategory.parentId

        return tuple(reversed(lPath))
