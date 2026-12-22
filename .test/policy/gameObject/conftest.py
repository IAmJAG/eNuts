# ==================================================================================
# .test/policy/gameObject/conftest.py
# ==================================================================================
# pytest fixtures for the game-object detection policy tests.
# ==================================================================================
from __future__ import annotations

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


@pytest.fixture
def detector():
    return FakeDetector()


@pytest.fixture
def policy(detector):
    return GameObjectPolicy(detector=detector)


@pytest.fixture
def runtime_config():
    return GameObjectRuntimeConfig()


@pytest.fixture
def sample_frame():
    return torch.rand(3, 480, 640, dtype=torch.float32)


@pytest.fixture
def sample_batch():
    return torch.rand(2, 3, 480, 640, dtype=torch.float32)


@pytest.fixture
def one_detection_output():
    return makeRawDetection(
        boxes=[[100.0, 50.0, 200.0, 150.0]],
        scores=[0.9],
        classIds=[0],
    )


@pytest.fixture
def empty_output():
    return []
