# ==================================================================================
"""Frame lifecycle smoke tests (GameObjectPolicy wrapper)."""

from __future__ import annotations

import pytest

from fluxCore.policy.gameObject import (
    GameObjectPolicy,
    GameObjectPolicyCore,
    ObjectCategory,
    ObjectTaxonomy,
)

from .conftest import FakeClassifier, FakeDetector, makeClassification, makeDetection


# ==================================================================================
class FakeFrame:
    """Dummy frame exposing a valid shape attribute."""

    shape = (480, 640, 3)


# ==================================================================================
def _build_wrapper() -> tuple[GameObjectPolicy, FakeDetector, FakeClassifier]:
    detector = FakeDetector([makeDetection(trackId="t1")])
    classifier = FakeClassifier({"t1": makeClassification(categoryId="cat-a")})
    taxonomy = ObjectTaxonomy(
        [ObjectCategory(categoryId="cat-a", name="Category A", parentId=None)]
    )
    core = GameObjectPolicyCore(detector=detector, classifier=classifier, taxonomy=taxonomy)
    return GameObjectPolicy(core=core), detector, classifier


# ==================================================================================
def test_frame_indices_increase_within_session() -> None:
    """Auto-assigned frame indices increase monotonically within a session."""
    wrapper, _, _ = _build_wrapper()

    frame = FakeFrame()
    wrapper.processFrame(frame=frame, screenId="s1", sessionId="sess")
    wrapper.processFrame(frame=frame, screenId="s1", sessionId="sess")

    assert wrapper._lastFrame[("s1", "sess")] == 1


# ==================================================================================
def test_explicit_frame_index_must_increase() -> None:
    """Passing a frameIndex that does not increase raises ValueError."""
    wrapper, _, _ = _build_wrapper()

    frame = FakeFrame()
    wrapper.processFrame(frame=frame, screenId="s1", sessionId="sess", frameIndex=0)
    with pytest.raises(ValueError, match="must increase within a session"):
        wrapper.processFrame(frame=frame, screenId="s1", sessionId="sess", frameIndex=0)


# ==================================================================================
def test_failed_processing_does_not_advance_wrapper_index() -> None:
    """When core processing fails, the wrapper's _lastFrame is not advanced."""
    wrapper, detector, _ = _build_wrapper()

    def failing_detect_and_track(frame, screenId, sessionId):
        raise RuntimeError("detector exploded")

    detector.detectAndTrack = failing_detect_and_track  # type: ignore[method-assign]

    frame = FakeFrame()
    with pytest.raises(RuntimeError, match="detector exploded"):
        wrapper.processFrame(frame=frame, screenId="s1", sessionId="sess")

    assert ("s1", "sess") not in wrapper._lastFrame
