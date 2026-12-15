# ==================================================================================
"""Classification smoke tests."""

from __future__ import annotations

from fluxCore.policy.gameObject import ObjectClassification

# ==================================================================================
def test_classification_valid() -> None:
    """A well-formed classification constructs without error."""
    c = ObjectClassification(categoryId="cat-a", confidence=0.75)
    assert c.categoryId == "cat-a"
    assert c.confidence == 0.75


# ==================================================================================
def test_classification_attributes_default_empty() -> None:
    """Attributes default to an empty mapping when not supplied."""
    c = ObjectClassification(categoryId="cat-a", confidence=0.5)
    assert dict(c.attributes) == {}
