# ==================================================================================
# .test/policy/gameObject/integration/test_policy_isolation.py
# ==================================================================================
# Phase 7, Task 7.1 — Verify policy isolation.
#
# The policy must be usable as an independent component without application
# services, video transport, tracking, OCR, or training.
# ==================================================================================
from __future__ import annotations

import importlib
import sys

import pytest
import torch

from fluxCore.policy.gameObject import (
    GameObjectPolicy,
    GameObjectRuntimeConfig,
)
from fluxCore.policy.gameObject.__detectorAdapter import (
    FakeDetector,
    makeRawDetection,
)


def test_import_policy_independently():
    """Policy can be imported without application or UI initialization."""
    # Re-import to confirm no side effects from app modules.
    assert importlib.import_module("fluxCore.policy.gameObject") is not None


def test_instantiate_without_application_services():
    """Policy instantiates with just a detector and config; no app services."""
    detector = FakeDetector(
        outputs={0: [makeRawDetection(
            boxes=[[0, 0, 10, 10]], scores=[0.9], classIds=[0]
        )]}
    )
    config = GameObjectRuntimeConfig()
    pol = GameObjectPolicy(detector=detector, config=config)
    assert pol is not None
    assert pol.config is config
    assert pol.detector is detector


def test_run_inference_using_supplied_tensor():
    """Run inference using a caller-supplied tensor; no stream needed."""
    detector = FakeDetector(
        outputs={0: [makeRawDetection(
            boxes=[[0, 0, 10, 10]], scores=[0.9], classIds=[0]
        )]}
    )
    pol = GameObjectPolicy(detector=detector)
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)
    assert result.frameWidth == 640
    assert result.frameHeight == 480
    assert len(result.detections) == 1


def test_policy_has_no_application_ui_dependency():
    """Policy does not import application or UI packages."""
    import fluxCore.policy.gameObject.__gameObjectPolicy as gp

    src = gp.__file__
    assert src is not None
    # Read the source and assert no app/UI imports.
    with open(src, "r") as f:
        code = f.read()
    forbidden = ["eNuts.UI", "eNuts.apps", "jAGQt", "fluxCore.stream"]
    for token in forbidden:
        assert token not in code, f"Policy must not reference {token}"


def test_policy_does_not_own_video_transport():
    """Policy has no video transport, packets, or stream references."""
    import fluxCore.policy.gameObject.__gameObjectPolicy as gp
    with open(gp.__file__, "r") as f:
        code = f.read()
    for token in ["Video", "stream", "packet", "transport", "ADB", "scrcpy"]:
        assert token.lower() not in code.lower(), (
            f"Policy must not own video transport (found '{token}')"
        )


def test_policy_does_not_implement_tracking():
    """Policy does not implement tracking or cross-frame identity."""
    import fluxCore.policy.gameObject.__gameObjectPolicy as gp
    with open(gp.__file__, "r") as f:
        code = f.read()
    for token in ["track", "tracker", "identity", "trajectory"]:
        assert token.lower() not in code.lower(), (
            f"Policy must not implement tracking (found '{token}')"
        )


def test_policy_does_not_perform_ocr():
    """Policy does not perform OCR or text interpretation."""
    import fluxCore.policy.gameObject.__gameObjectPolicy as gp
    with open(gp.__file__, "r") as f:
        code = f.read()
    for token in ["ocr", "text", "tesseract", "readtext"]:
        assert token.lower() not in code.lower(), (
            f"Policy must not perform OCR (found '{token}')"
        )


def test_policy_does_not_own_training():
    """Policy does not perform training or model evolution."""
    import fluxCore.policy.gameObject.__gameObjectPolicy as gp
    with open(gp.__file__, "r") as f:
        code = f.read()
    for token in ["train", "evolve", "optimizer", "backward", "fit"]:
        assert token.lower() not in code.lower(), (
            f"Policy must not own training (found '{token}')"
        )
