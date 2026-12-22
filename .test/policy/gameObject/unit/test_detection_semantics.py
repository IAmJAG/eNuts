# ==================================================================================
# .test/policy/gameObject/unit/test_detection_semantics.py
# ==================================================================================
# Unit tests for detection semantics: confidence filtering, prediction
# retention, class-aware NMS, and maximum-detections capping.
# ==================================================================================
from __future__ import annotations

import pytest
import torch

from fluxCore.policy.gameObject.__detectorAdapter import makeRawDetection
from fluxCore.policy.gameObject.__detectionSemantics import (
    capDetections,
    classAwareNMS,
    filterAndRetain,
    toDetectionTuples,
)


def _raw(boxes, scores, classIds):
    return makeRawDetection(boxes, scores, classIds)


# ------------------------------------------------------------------ filterAndRetain
def test_confidence_filter_below_threshold_removed():
    raw = _raw(
        boxes=[[0, 0, 10, 10]],
        scores=[0.1],
        classIds=[0],
    )
    cands = filterAndRetain(raw, 0.25, "ALL", 1)
    assert cands == []


def test_confidence_filter_equal_to_threshold_kept():
    raw = _raw(
        boxes=[[0, 0, 10, 10]],
        scores=[0.25],
        classIds=[0],
    )
    cands = filterAndRetain(raw, 0.25, "ALL", 1)
    assert len(cands) == 1
    assert cands[0].score == 0.25


def test_confidence_filter_above_threshold_kept():
    raw = _raw(
        boxes=[[0, 0, 10, 10]],
        scores=[0.9],
        classIds=[0],
    )
    cands = filterAndRetain(raw, 0.25, "ALL", 1)
    assert len(cands) == 1
    assert cands[0].score == 0.9


def test_no_qualifying_predictions_discarded():
    raw = _raw(
        boxes=[[0, 0, 10, 10]],
        scores=[0.1],
        classIds=[0],
    )
    cands = filterAndRetain(raw, 0.5, "ALL", 1)
    assert cands == []


def test_multiple_class_predictions_sorted_descending():
    # One candidate with two class hypotheses; both above threshold.
    raw = _raw(
        boxes=[[0, 0, 10, 10], [0, 0, 10, 10]],
        scores=[0.9, 0.6],
        classIds=[0, 1],
    )
    cands = filterAndRetain(raw, 0.5, "ALL", 1)
    # Two separate candidate detections (one per box), each with one prediction.
    assert len(cands) == 2
    assert cands[0].score == 0.9
    assert cands[1].score == 0.6


def test_candidates_sorted_by_leading_confidence_descending():
    raw = _raw(
        boxes=[[0, 0, 10, 10], [20, 20, 30, 30], [40, 40, 50, 50]],
        scores=[0.5, 0.9, 0.7],
        classIds=[0, 1, 2],
    )
    cands = filterAndRetain(raw, 0.4, "ALL", 1)
    assert [c.score for c in cands] == [0.9, 0.7, 0.5]


# ------------------------------------------------------------------ retention
def test_all_mode_retains_all_qualifying():
    raw = _raw(
        boxes=[[0, 0, 10, 10], [20, 20, 30, 30]],
        scores=[0.9, 0.7],
        classIds=[0, 1],
    )
    cands = filterAndRetain(raw, 0.5, "ALL", 1)
    assert len(cands) == 2


def test_top_k_retains_at_most_k():
    raw = _raw(
        boxes=[[0, 0, 10, 10], [20, 20, 30, 30], [40, 40, 50, 50]],
        scores=[0.9, 0.8, 0.7],
        classIds=[0, 1, 2],
    )
    cands = filterAndRetain(raw, 0.5, "TOP_K", 2)
    assert len(cands) == 2
    assert [c.score for c in cands] == [0.9, 0.8]


def test_top_k_k_equals_one():
    raw = _raw(
        boxes=[[0, 0, 10, 10], [20, 20, 30, 30]],
        scores=[0.9, 0.8],
        classIds=[0, 1],
    )
    cands = filterAndRetain(raw, 0.5, "TOP_K", 1)
    assert len(cands) == 1
    assert cands[0].score == 0.9


def test_top_k_greater_than_available():
    raw = _raw(
        boxes=[[0, 0, 10, 10]],
        scores=[0.9],
        classIds=[0],
    )
    cands = filterAndRetain(raw, 0.5, "TOP_K", 100)
    assert len(cands) == 1


def test_retention_happens_after_confidence_filtering():
    # Only one prediction above threshold; TOP_K=2 still returns one.
    raw = _raw(
        boxes=[[0, 0, 10, 10], [20, 20, 30, 30]],
        scores=[0.9, 0.1],
        classIds=[0, 1],
    )
    cands = filterAndRetain(raw, 0.5, "TOP_K", 2)
    assert len(cands) == 1


# ------------------------------------------------------------------ class-aware NMS
def test_nms_suppresses_same_class_overlap():
    # Two same-class boxes with high IoU; lower-confidence suppressed.
    cands = [
        _cand(box=[0, 0, 100, 100], score=0.9, cls=0),
        _cand(box=[10, 10, 110, 110], score=0.7, cls=0),  # overlaps heavily
    ]
    kept = classAwareNMS(cands, 0.5)
    assert len(kept) == 1
    assert kept[0].score == 0.9


def test_nms_does_not_suppress_different_classes():
    # Different classes with overlapping boxes are both kept.
    cands = [
        _cand(box=[0, 0, 100, 100], score=0.9, cls=0),
        _cand(box=[10, 10, 110, 110], score=0.8, cls=1),
    ]
    kept = classAwareNMS(cands, 0.5)
    assert len(kept) == 2


def test_nms_below_iou_threshold_keeps_both():
    # Slight overlap below threshold; both kept even if same class.
    cands = [
        _cand(box=[0, 0, 100, 100], score=0.9, cls=0),
        _cand(box=[90, 90, 190, 190], score=0.8, cls=0),  # small overlap
    ]
    kept = classAwareNMS(cands, 0.5)
    assert len(kept) == 2


def test_nms_empty_candidates():
    assert classAwareNMS([], 0.5) == []


def test_nms_multiple_class_hypotheses_per_detection():
    # A detection with multiple hypotheses uses leading prediction for NMS.
    cands = [
        _cand(
            box=[0, 0, 100, 100],
            score=0.9,
            cls=0,
            predictions=[(0, 0.9), (1, 0.6)],
        ),
        _cand(
            box=[10, 10, 110, 110],
            score=0.8,
            cls=0,
            predictions=[(0, 0.8)],
        ),
    ]
    kept = classAwareNMS(cands, 0.5)
    assert len(kept) == 1  # same class, suppressed


# ------------------------------------------------------------------ max detections
def test_max_detections_no_detections():
    assert capDetections([], 10) == []


def test_max_detections_fewer_than_max():
    cands = [_cand(box=[0, 0, 10, 10], score=0.9, cls=0)]
    assert capDetections(cands, 10) == cands


def test_max_detections_more_than_max():
    cands = [
        _cand(box=[0, 0, 10, 10], score=0.9, cls=0),
        _cand(box=[20, 20, 30, 30], score=0.8, cls=1),
        _cand(box=[40, 40, 50, 50], score=0.7, cls=2),
    ]
    capped = capDetections(cands, 2)
    assert len(capped) == 2
    assert capped[0].score == 0.9
    assert capped[1].score == 0.8


def test_max_detections_does_not_cap_predictions_within_detection():
    # capDetections operates on detection records only; predictions per
    # detection are untouched (verified at adapter level).
    cands = [_cand(box=[0, 0, 10, 10], score=0.9, cls=0, predictions=[(0, 0.9), (1, 0.8)])]
    capped = capDetections(cands, 1)
    assert len(capped) == 1
    assert len(capped[0].predictions) == 2


# ------------------------------------------------------------------ helpers
def _cand(box, score, cls, predictions=None):
    from fluxCore.policy.gameObject.__detectionSemantics import _Candidate

    if predictions is None:
        predictions = [(cls, score)]
    return _Candidate(
        box=torch.tensor(box, dtype=torch.float32),
        predictions=predictions,
        score=score,
    )


def test_to_detection_tuples():
    cands = [
        _cand(box=[0, 0, 10, 10], score=0.9, cls=0, predictions=[(0, 0.9)]),
    ]
    tuples = toDetectionTuples(cands)
    assert len(tuples) == 1
    box, preds = tuples[0]
    assert torch.equal(box, torch.tensor([0, 0, 10, 10], dtype=torch.float32))
    assert preds == ((0, 0.9),)
