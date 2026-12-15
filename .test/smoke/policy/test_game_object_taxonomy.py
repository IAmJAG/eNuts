# ==================================================================================
"""Taxonomy smoke tests."""

from __future__ import annotations

import pytest

from fluxCore.policy.gameObject import ObjectCategory, ObjectTaxonomy

# ==================================================================================
SEED_CATEGORIES = (
    ObjectCategory(categoryId="root", name="Root", parentId=None),
    ObjectCategory(categoryId="animal", name="Animal", parentId="root"),
    ObjectCategory(categoryId="dog", name="Dog", parentId="animal"),
    ObjectCategory(categoryId="cat", name="Cat", parentId="animal"),
)


# ==================================================================================
def test_taxonomy_parent_child_path() -> None:
    """getPath walks the parent chain and returns names root->leaf."""
    taxonomy = ObjectTaxonomy(list(SEED_CATEGORIES))
    assert taxonomy.getPath("dog") == ("Root", "Animal", "Dog")
    assert taxonomy.getPath("cat") == ("Root", "Animal", "Cat")
    assert taxonomy.getPath("root") == ("Root",)


# ==================================================================================
def test_taxonomy_get_category_and_contains() -> None:
    """getCategory returns the category; contains reports membership."""
    taxonomy = ObjectTaxonomy(list(SEED_CATEGORIES))
    assert taxonomy.getCategory("dog").name == "Dog"
    assert taxonomy.contains("animal") is True
    assert taxonomy.contains("missing") is False


# ==================================================================================
def test_taxonomy_duplicate_category_id_raises() -> None:
    """Registering the same CategoryId twice raises ValueError."""
    taxonomy = ObjectTaxonomy()
    taxonomy.addCategory(ObjectCategory(categoryId="dup", name="Dup"))
    with pytest.raises(ValueError, match="already exists"):
        taxonomy.addCategory(ObjectCategory(categoryId="dup", name="Dup2"))


# ==================================================================================
def test_taxonomy_missing_parent_raises() -> None:
    """Adding a category whose parent is not yet registered raises KeyError."""
    taxonomy = ObjectTaxonomy()
    with pytest.raises(KeyError, match="Parent category not found"):
        taxonomy.addCategory(ObjectCategory(categoryId="child", name="Child", parentId="absent"))


# ==================================================================================
def test_taxonomy_get_path_unknown_category_raises() -> None:
    """getPath for an unknown category raises KeyError."""
    taxonomy = ObjectTaxonomy(list(SEED_CATEGORIES))
    with pytest.raises(KeyError, match="Category not found"):
        taxonomy.getPath("no-such-category")
