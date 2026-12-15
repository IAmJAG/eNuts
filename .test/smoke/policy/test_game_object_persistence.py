# ==================================================================================
"""Persistence smoke tests (ObjectPersistence.update/getRecords/clearScope)."""

from __future__ import annotations

import pytest

from fluxCore.policy.gameObject import ObjectCategory, ObjectTaxonomy
from fluxCore.policy.gameObject.__objectPersistence import ObjectPersistence

from .conftest import FakeClassifier, FakeDetector, makeClassification, makeDetection

# ==================================================================================
def _taxonomy_with(*categoryIds: str) -> ObjectTaxonomy:
    cats = [
        ObjectCategory(categoryId=cid, name=cid.title(), parentId=None)
        for cid in categoryIds
    ]
    return ObjectTaxonomy(cats)


# ==================================================================================
def test_persistence_first_appearance_creates_record() -> None:
    """First frame for a track creates a record with firstSeenFrame == frameIndex."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    detections = [makeDetection(trackId="t1")]
    classifications = {"t1": makeClassification(categoryId="cat-a")}

    results = persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=detections,
        classifications=classifications,
        taxonomy=taxonomy,
    )

    assert len(results) == 1
    assert results[0].trackId == "t1"
    assert results[0].categoryId == "cat-a"
    assert results[0].visible is True


# ==================================================================================
def test_persistence_continued_visibility_updates_last_seen() -> None:
    """Re-detecting the same track updates lastSeenFrame and keeps visible True."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    detections = [makeDetection(trackId="t1")]
    classifications = {"t1": makeClassification(categoryId="cat-a")}

    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=detections,
        classifications=classifications,
        taxonomy=taxonomy,
    )
    results = persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=5,
        detections=detections,
        classifications=classifications,
        taxonomy=taxonomy,
    )

    assert results[0].firstSeenFrame == 0
    assert results[0].lastSeenFrame == 5
    assert results[0].visible is True


# ==================================================================================
def test_persistence_disappearance_marks_invisible() -> None:
    """A track seen in frame 0 but absent in frame 1 is marked invisible."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    detections_frame0 = [makeDetection(trackId="t1")]
    classifications_frame0 = {"t1": makeClassification(categoryId="cat-a")}

    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=detections_frame0,
        classifications=classifications_frame0,
        taxonomy=taxonomy,
    )
    results = persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=1,
        detections=[],
        classifications={},
        taxonomy=taxonomy,
    )

    assert results == ()
    stored = persistence.getRecords("s1", "sess", includeInvisible=True)
    assert len(stored) == 1
    assert stored[0].visible is False


# ==================================================================================
def test_persistence_reappearance_restores_visible() -> None:
    """A track that disappears then reappears is visible again."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    det0 = [makeDetection(trackId="t1")]
    cls0 = {"t1": makeClassification(categoryId="cat-a")}

    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=det0,
        classifications=cls0,
        taxonomy=taxonomy,
    )
    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=1,
        detections=[],
        classifications={},
        taxonomy=taxonomy,
    )
    results = persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=2,
        detections=det0,
        classifications=cls0,
        taxonomy=taxonomy,
    )

    assert results[0].visible is True


# ==================================================================================
def test_persistence_duplicate_track_id_in_frame_raises() -> None:
    """Two detections with the same TrackId in one frame raises ValueError."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    detections = [
        makeDetection(trackId="t1"),
        makeDetection(trackId="t1"),
    ]

    with pytest.raises(ValueError, match="Duplicate TrackId"):
        persistence.update(
            screenId="s1",
            sessionId="sess",
            frameIndex=0,
            detections=detections,
            classifications={},
            taxonomy=taxonomy,
        )


# ==================================================================================
def test_persistence_clear_scope_removes_records() -> None:
    """ClearScope removes records for the given screen/session."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    detections = [makeDetection(trackId="t1")]
    classifications = {"t1": makeClassification(categoryId="cat-a")}

    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=detections,
        classifications=classifications,
        taxonomy=taxonomy,
    )
    persistence.clearScope(screenId="s1", sessionId="sess")

    assert persistence.getRecords("s1", "sess", includeInvisible=True) == ()


# ==================================================================================
def test_duplicate_track_id_does_not_partially_update_records() -> None:
    """A duplicate ID must not partially mutate existing records."""
    persistence = ObjectPersistence()
    taxonomy = _taxonomy_with("cat-a")
    originalDetection = makeDetection(
        trackId="t1",
        boundingBox=(0.0, 0.0, 10.0, 10.0),
    )
    persistence.update(
        screenId="s1",
        sessionId="sess",
        frameIndex=0,
        detections=[originalDetection],
        classifications={},
        taxonomy=taxonomy,
    )
    updatedDetection = makeDetection(
        trackId="t1",
        boundingBox=(20.0, 20.0, 30.0, 30.0),
    )
    duplicateDetection = makeDetection(trackId="t1")
    with pytest.raises(ValueError, match="Duplicate TrackId"):
        persistence.update(
            screenId="s1",
            sessionId="sess",
            frameIndex=1,
            detections=[updatedDetection, duplicateDetection],
            classifications={},
            taxonomy=taxonomy,
        )
    stored = persistence.getRecords(
        "s1",
        "sess",
        includeInvisible=True,
    )
    assert len(stored) == 1
    assert stored[0].boundingBox == (0.0, 0.0, 10.0, 10.0)
    assert stored[0].lastSeenFrame == 0
