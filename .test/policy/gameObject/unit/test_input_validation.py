# ==================================================================================
# .test/policy/gameObject/unit/test_input_validation.py
# ==================================================================================
# Unit tests for GameObjectPolicy input validation.
# ==================================================================================
from __future__ import annotations

import pytest
import torch

from fluxCore.policy.gameObject import (
    GameObjectInputError,
    GameObjectPolicy,
    GameObjectRuntimeConfig,
)
from fluxCore.policy.gameObject.__detectorAdapter import FakeDetector


def _policy():
    return GameObjectPolicy(detector=FakeDetector())


def test_chw_input_accepted():
    pol = _policy()
    frame = torch.rand(3, 480, 640, dtype=torch.float32)
    result = pol.processFrame(frame, frameIndex=0)
    assert result.frameWidth == 640
    assert result.frameHeight == 480
    assert result.frameIndex == 0


def test_bchw_input_accepted():
    pol = _policy()
    frames = torch.rand(2, 3, 480, 640, dtype=torch.float32)
    results = pol.processBatch(frames, frameIndices=[0, 1])
    assert len(results) == 2
    assert results[0].frameIndex == 0
    assert results[1].frameIndex == 1


def test_invalid_rank_2d_rejected():
    pol = _policy()
    frame = torch.rand(480, 640, dtype=torch.float32)
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_invalid_rank_5d_rejected():
    pol = _policy()
    frames = torch.rand(1, 3, 4, 4, 4, dtype=torch.float32)
    with pytest.raises(GameObjectInputError):
        pol.processBatch(frames, frameIndices=[0])


def test_invalid_channel_count_rejected():
    pol = _policy()
    frame = torch.rand(1, 480, 640, dtype=torch.float32)  # 1 channel
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_invalid_dtype_rejected():
    pol = _policy()
    frame = torch.rand(3, 480, 640, dtype=torch.float64)
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_out_of_range_values_rejected():
    pol = _policy()
    frame = torch.rand(3, 480, 640, dtype=torch.float32) * 2.0  # > 1
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_negative_values_rejected():
    pol = _policy()
    frame = -torch.rand(3, 480, 640, dtype=torch.float32)
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_zero_sized_spatial_dimensions_rejected():
    pol = _policy()
    frame = torch.rand(3, 0, 640, dtype=torch.float32)
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)


def test_input_error_not_operational_failure():
    pol = _policy()
    frame = torch.rand(1, 480, 640, dtype=torch.float32)  # bad channels
    with pytest.raises(GameObjectInputError):
        pol.processFrame(frame, frameIndex=0)
    # Input errors must not increment the operational failure counter.
    assert pol.failureCount == 0


def test_non_tensor_input_rejected():
    pol = _policy()
    with pytest.raises(GameObjectInputError):
        pol.processFrame("not a tensor", frameIndex=0)  # type: ignore[arg-type]


def test_frame_index_mismatch_rejected():
    pol = _policy()
    frames = torch.rand(2, 3, 480, 640, dtype=torch.float32)
    with pytest.raises(GameObjectInputError):
        pol.processBatch(frames, frameIndices=[0])  # only 1 index for batch of 2
