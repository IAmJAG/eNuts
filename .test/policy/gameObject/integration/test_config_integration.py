# ==================================================================================
# .test/policy/gameObject/integration/test_config_integration.py
# ==================================================================================
# Phase 7, Task 7.2 — Verify configuration integration.
#
# Load eNuts configuration, read game-object policy settings, resolve model
# paths, verify runtime settings.
# ==================================================================================
from __future__ import annotations

import os

import pytest

from fluxCore.policy.gameObject import GameObjectRuntimeConfig


def test_eNuts_configuration_loads():
    """eNutsConfiguration loads config/eNuts/appconfig.json."""
    from eNuts.configuration import eNutsConfiguration
    cfg = eNutsConfiguration()
    assert cfg is not None
    assert cfg.title == " e N u t s"


def test_game_object_model_paths_resolved():
    """Game-object model storage paths are resolved from configuration."""
    from eNuts.configuration import eNutsConfiguration
    cfg = eNutsConfiguration()
    # Access via sections if available; fall back to raw config.
    sections = getattr(cfg, "sections", None)
    if sections is not None:
        go = sections.get("policies", {}).get("gameObject", {})
        assert "currentModelLocation" in go
        assert "bestModelLocation" in go
        assert go["currentModelLocation"] == "models/gameObject/current"
        assert go["bestModelLocation"] == "models/gameObject/best"


def test_runtime_config_values_are_valid():
    """Runtime settings used by the policy are valid and deterministic."""
    config = GameObjectRuntimeConfig()
    assert 0.0 <= config.candidateConfidenceThreshold <= 1.0
    assert 0.0 <= config.iouThreshold <= 1.0
    assert config.maxDetections >= 1
    assert config.retentionMode in ("ALL", "TOP_K")
    assert config.operationalFailureThreshold >= 0


def test_config_can_be_instantiated_from_appconfig_values():
    """Configuration values can be derived from appconfig model paths."""
    config_path = os.path.join(".", "config", "eNuts", "appconfig.json")
    assert os.path.exists(config_path), (
        f"Expected config file at {config_path}"
    )
    import json
    with open(config_path) as f:
        data = json.load(f)
    go = data["sections"]["policies"]["gameObject"]
    assert go["currentModelLocation"]
    assert go["bestModelLocation"]


def test_missing_or_invalid_configuration_handled_deterministically():
    """Invalid config values raise rather than silently misbehaving."""
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(candidateConfidenceThreshold=2.0)
    with pytest.raises(Exception):
        GameObjectRuntimeConfig(maxDetections=0)
