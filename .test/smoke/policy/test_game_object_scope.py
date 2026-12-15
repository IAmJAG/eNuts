# ==================================================================================
"""Scope isolation smoke tests."""

from __future__ import annotations

from fluxCore.policy.gameObject import (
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
def test_scope_isolation_different_screens() -> None:
    """Records for different screens remain separate."""
    detector = FakeDetector([makeDetection(trackId="t1")])
    classifier = FakeClassifier({"t1": makeClassification(categoryId="cat-a")})
    taxonomy = ObjectTaxonomy(
        [ObjectCategory(categoryId="cat-a", name="Category A", parentId=None)]
    )
    core = GameObjectPolicyCore(detector=detector, classifier=classifier, taxonomy=taxonomy)

    frame = FakeFrame()
    core.processFrame(frame=frame, screenId="screen-a", sessionId="sess", frameIndex=0)
    core.processFrame(frame=frame, screenId="screen-b", sessionId="sess", frameIndex=0)

    records_a = core.getRecords(screenId="screen-a", sessionId="sess")
    records_b = core.getRecords(screenId="screen-b", sessionId="sess")

    assert len(records_a) == 1
    assert len(records_b) == 1
    assert records_a[0].trackId == "t1"
    assert records_b[0].trackId == "t1"


# ==================================================================================
def test_scope_isolation_different_sessions() -> None:
    """Records for different sessions under the same screen remain separate."""
    detector = FakeDetector([makeDetection(trackId="t1")])
    classifier = FakeClassifier({"t1": makeClassification(categoryId="cat-a")})
    taxonomy = ObjectTaxonomy(
        [ObjectCategory(categoryId="cat-a", name="Category A", parentId=None)]
    )
    core = GameObjectPolicyCore(detector=detector, classifier=classifier, taxonomy=taxonomy)

    frame = FakeFrame()
    core.processFrame(frame=frame, screenId="screen-a", sessionId="sess-1", frameIndex=0)
    core.processFrame(frame=frame, screenId="screen-a", sessionId="sess-2", frameIndex=0)

    records_1 = core.getRecords(screenId="screen-a", sessionId="sess-1")
    records_2 = core.getRecords(screenId="screen-a", sessionId="sess-2")

    assert len(records_1) == 1
    assert len(records_2) == 1
