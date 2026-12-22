# ==================================================================================
# .test/policy/gameObject/unit/test_runtime_config.py
# ==================================================================================
# Unit tests for GameObjectRuntimeConfig (runtime detection settings).
# ==================================================================================
from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from fluxCore.policy.gameObject import GameObjectRuntimeConfig


def test_default_config_valid():
    cfg = GameObjectRuntimeConfig()
    assert cfg.candidateConfidenceThreshold == 0.25
    assert cfg.iouThreshold == 0.45
    assert cfg.maxDetections == 100
    assert cfg.retentionMode == "ALL"
    assert cfg.retentionK == 1
    assert cfg.operationalFailureThreshold == 3


def test_valid_config_all_modes():
    cfg = GameObjectRuntimeConfig(
        candidateConfidenceThreshold=0.5,
        iouThreshold=0.6,
        maxDetections=10,
        retentionMode="TOP_K",
        retentionK=3,
        operationalFailureThreshold=5,
    )
    assert cfg.candidateConfidenceThreshold == 0.5
    assert cfg.retentionMode == "TOP_K"
    assert cfg.retentionK == 3


def test_invalid_confidence_threshold_below_zero():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(candidateConfidenceThreshold=-0.1)


def test_invalid_confidence_threshold_above_one():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(candidateConfidenceThreshold=1.1)


def test_invalid_iou_threshold():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(iouThreshold=-0.5)


def test_invalid_max_detections_zero():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(maxDetections=0)


def test_invalid_max_detections_negative():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(maxDetections=-5)


def test_invalid_retention_mode():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(retentionMode="NONE")  # type: ignore[arg-type]


def test_invalid_retention_k_for_top_k():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(retentionMode="TOP_K", retentionK=0)


def test_invalid_retention_k_negative():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(retentionMode="TOP_K", retentionK=-1)


def test_invalid_operational_threshold_negative():
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(operationalFailureThreshold=-1)


def test_with_changes_returns_new_config():
    base = GameObjectRuntimeConfig()
    changed = base.withChanges(candidateConfidenceThreshold=0.7, maxDetections=5)
    assert base.candidateConfidenceThreshold == 0.25  # original unchanged
    assert changed.candidateConfidenceThreshold == 0.7
    assert changed.maxDetections == 5
    assert changed.iouThreshold == base.iouThreshold  # preserved


def test_with_changes_invalid_rejected():
    base = GameObjectRuntimeConfig()
    with pytest.raises(Exception):
        base.withChanges(maxDetections=0)


def test_config_immutable():
    cfg = GameObjectRuntimeConfig()
    with pytest.raises((AttributeError, FrozenInstanceError)):
        cfg.maxDetections = 50  # type: ignore[misc]


def test_operational_threshold_persistence_roundtrip():
    """Task 4.4: threshold is persistently configurable and round-trips.

    Serializes to a plain dict (representing config save), then reconstructs
    (representing config load). The value is preserved.
    """
    import dataclasses

    original = GameObjectRuntimeConfig(operationalFailureThreshold=7)
    serialized = dataclasses.asdict(original)
    restored = GameObjectRuntimeConfig(**serialized)
    assert restored.operationalFailureThreshold == 7
    assert restored == original


def test_operational_threshold_default_is_deterministic():
    """Task 4.4: default behavior is deterministic."""
    cfg = GameObjectRuntimeConfig()
    assert cfg.operationalFailureThreshold == 3
    assert GameObjectRuntimeConfig().operationalFailureThreshold == 3


def test_invalid_threshold_values_rejected():
    """Task 4.4: invalid threshold values are rejected."""
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(operationalFailureThreshold=-1)
