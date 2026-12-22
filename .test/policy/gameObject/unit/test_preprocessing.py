# ==================================================================================
# .test/policy/gameObject/unit/test_preprocessing.py
# ==================================================================================
# Unit tests for letterbox preprocessing and coordinate restoration.
# ==================================================================================
from __future__ import annotations

import pytest
import torch

from fluxCore.policy.gameObject.__preprocessing import (
    letterboxResize,
    restoreBoxes,
    preprocessBatch,
)


def _make_frame(width: int, height: int) -> torch.Tensor:
    return torch.rand(3, height, width, dtype=torch.float32)


# ------------------------------------------------------------------ letterboxResize
def test_letterbox_returns_target_dimensions():
    frame = _make_frame(1920, 1080)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    assert letterboxed.shape == (3, 384, 640)
    assert restore.targetWidth == 640
    assert restore.targetHeight == 384


def test_letterbox_preserves_aspect_ratio():
    # Tall image: scale limited by height.
    frame = _make_frame(400, 800)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    # scale = min(640/400, 384/800) = min(1.6, 0.48) = 0.48
    assert restore.scale == pytest.approx(0.48, abs=1e-6)
    assert restore.newWidth == round(400 * 0.48)
    assert restore.newHeight == round(800 * 0.48)


def test_letterbox_wide_image():
    frame = _make_frame(1920, 400)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    # scale = min(640/1920, 384/400) = min(0.333, 0.96) = 0.333
    assert restore.scale == pytest.approx(640 / 1920, abs=1e-6)
    assert restore.newWidth == 640


def test_letterbox_invalid_rank():
    frame = torch.rand(3, 4, 4, 4)
    with pytest.raises(ValueError):
        letterboxResize(frame, 640, 384)


def test_letterbox_zero_spatial_dim():
    frame = torch.rand(3, 0, 10)
    with pytest.raises(ValueError):
        letterboxResize(frame, 640, 384)


# ------------------------------------------------------------------ restoreBoxes
def test_restore_boxes_identity_when_no_padding_scale_one():
    # Square frame equal to target: scale=1, no padding.
    frame = _make_frame(640, 384)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    assert restore.scale == 1.0
    assert restore.padX == 0.0
    assert restore.padY == 0.0

    boxes = torch.tensor(
        [[100.0, 50.0, 200.0, 150.0]], dtype=torch.float32
    )
    restored = restoreBoxes(boxes, restore)
    # Normalized against original (640x384).
    assert restored[0, 0] == pytest.approx(100.0 / 640)
    assert restored[0, 1] == pytest.approx(50.0 / 384)
    assert restored[0, 2] == pytest.approx(200.0 / 640)
    assert restored[0, 3] == pytest.approx(150.0 / 384)


def test_restore_boxes_with_letterbox_padding():
    # 1920x1080 -> target 640x384. scale = min(640/1920, 384/1080) = 0.3333
    frame = _make_frame(1920, 1080)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    assert restore.scale == pytest.approx(640 / 1920, abs=1e-6)
    # newW = round(1920 * 0.3333) = 640, newH = round(1080 * 0.3333) = 360
    # padY = (384 - 360) / 2 = 12
    assert restore.newHeight == 360
    assert restore.padY == 12.0

    # A box in model-input space at y=360..372 (inside the resized content,
    # below the top padding of 12px).
    boxes = torch.tensor(
        [[100.0, 12 + 60.0, 200.0, 12 + 72.0]], dtype=torch.float32
    )
    restored = restoreBoxes(boxes, restore)
    # x: (100 - 0) / 0.3333 / 1920 = 100/0.3333/1920
    expected_x1 = 100.0 / restore.scale / 1920.0
    expected_y1 = (12 + 60.0 - restore.padY) / restore.scale / 1080.0
    expected_x2 = 200.0 / restore.scale / 1920.0
    expected_y2 = (12 + 72.0 - restore.padY) / restore.scale / 1080.0
    assert restored[0, 0] == pytest.approx(expected_x1, abs=1e-4)
    assert restored[0, 1] == pytest.approx(expected_y1, abs=1e-4)
    assert restored[0, 2] == pytest.approx(expected_x2, abs=1e-4)
    assert restored[0, 3] == pytest.approx(expected_y2, abs=1e-4)


def test_restore_boxes_within_bounds():
    # Extreme box at the edge of model input should clamp to [0, 1].
    frame = _make_frame(1920, 1080)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    boxes = torch.tensor(
        [[-50.0, -50.0, 700.0, 450.0]], dtype=torch.float32
    )
    restored = restoreBoxes(boxes, restore)
    assert torch.all(restored >= 0.0)
    assert torch.all(restored <= 1.0)
    assert restored[0, 0] <= restored[0, 2]
    assert restored[0, 1] <= restored[0, 3]


def test_restore_boxes_empty():
    frame = _make_frame(640, 384)
    letterboxed, restore = letterboxResize(frame, 640, 384)
    boxes = torch.empty(0, 4, dtype=torch.float32)
    restored = restoreBoxes(boxes, restore)
    assert restored.shape == (0, 4)


# ------------------------------------------------------------------ preprocessBatch
def test_preprocess_batch_uniform_output():
    frames = torch.stack([_make_frame(1920, 1080), _make_frame(640, 480)])
    modelInput, restoreInfos = preprocessBatch(frames, 640, 384)
    assert modelInput.shape == (2, 3, 384, 640)
    assert len(restoreInfos) == 2
    assert restoreInfos[0].originalWidth == 1920
    assert restoreInfos[0].originalHeight == 1080
    assert restoreInfos[1].originalWidth == 640
    assert restoreInfos[1].originalHeight == 480


def test_preprocess_batch_different_dimensions():
    # Different original dimensions are letterboxed to the same target.
    frames = torch.stack([_make_frame(1280, 720), _make_frame(640, 480)])
    modelInput, restoreInfos = preprocessBatch(frames, 640, 384)
    assert modelInput.shape == (2, 3, 384, 640)
    assert restoreInfos[0].originalWidth == 1280
    assert restoreInfos[1].originalWidth == 640


def test_preprocess_batch_invalid_rank():
    frames = torch.rand(3, 4, 4)
    with pytest.raises(ValueError):
        preprocessBatch(frames, 640, 384)


def test_preprocess_batch_cuda_if_available():
    if not torch.cuda.is_available():
        pytest.skip("CUDA not available")
    frame = _make_frame(640, 384).cuda()
    letterboxed, restore = letterboxResize(frame, 640, 384)
    assert letterboxed.device.type == "cuda"
