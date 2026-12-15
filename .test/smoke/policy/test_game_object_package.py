# ==================================================================================
"""Package import smoke tests for fluxCore.policy.gameObject."""

from __future__ import annotations

import fluxCore.policy.gameObject as policy

# ==================================================================================
EXPECTED_NAMES = (
    "GameObjectPolicy",
    "GameObjectPolicyCore",
    "ObjectCategory",
    "ObjectClassification",
    "ObjectDetection",
    "ObjectPersistence",
    "ObjectRecord",
    "ObjectResult",
    "ObjectTaxonomy",
)


# ==================================================================================
def test_package_imports_succeed() -> None:
    """Importing fluxCore.policy.gameObject must not raise."""
    assert policy is not None


# ==================================================================================
def test_all_expected_names_exported() -> None:
    """Every documented public name is reachable from the package."""
    for name in EXPECTED_NAMES:
        assert hasattr(policy, name), f"missing export: {name}"


# ==================================================================================
def test___all___matches_exports() -> None:
    """__all__ lists exactly the expected public names (order-insensitive)."""
    assert sorted(policy.__all__) == sorted(EXPECTED_NAMES)
