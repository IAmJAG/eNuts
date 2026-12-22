# ==================================================================================
# Detection semantics: confidence filtering, prediction retention, class-aware
# NMS, and maximum-detections capping.
#
# These operate on RawDetection instances and produce lists of
# ObjectDetection-ready tuples (box, predictions) in model-input space.
# Coordinate restoration/normalization is handled separately by the adapter.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from dataclasses import dataclass
from typing import Literal

# ==================================================================================
import torch
from torch import Tensor

# ==================================================================================
from .__detectorAdapter import RawDetection

# ==================================================================================
RetentionMode = Literal["ALL", "TOP_K"]
# ==================================================================================

# ==================================================================================
@dataclass(frozen=True)
class _Candidate:
    """Internal representation of one candidate detection before NMS."""

    box: Tensor  # (4,) XYXY in model-input space
    predictions: list[tuple[int, float]]  # [(classId, confidence), ...]
    score: float  # leading (highest) retained prediction confidence

# ==================================================================================
def _iou(boxA: Tensor, boxB: Tensor) -> float:
    """Intersection-over-union of two XYXY boxes."""
    x1 = max(float(boxA[0]), float(boxB[0]))
    y1 = max(float(boxA[1]), float(boxB[1]))
    x2 = min(float(boxA[2]), float(boxB[2]))
    y2 = min(float(boxA[3]), float(boxB[3]))

    interW = max(0.0, x2 - x1)
    interH = max(0.0, y2 - y1)
    inter = interW * interH

    areaA = max(0.0, float(boxA[2]) - float(boxA[0])) * max(
        0.0, float(boxA[3]) - float(boxA[1])
    )
    areaB = max(0.0, float(boxB[2]) - float(boxB[0])) * max(
        0.0, float(boxB[3]) - float(boxB[1])
    )
    union = areaA + areaB - inter
    if union <= 0.0:
        return 0.0
    return inter / union

# ==================================================================================
def filterAndRetain(
    raw: RawDetection,
    confidenceThreshold: float,
    retentionMode: RetentionMode,
    retentionK: int,
) -> list[_Candidate]:
    """Apply candidate confidence threshold and prediction retention.

    For each candidate detection:
      1. Remove class predictions below the candidate confidence threshold.
      2. Sort remaining predictions by descending confidence.
      3. ALL: retain every qualifying prediction. TOP_K: retain at most K.
      4. Discard the candidate if no predictions remain.

    Returns a list of _Candidate instances (one per surviving detection),
    each with its box and retained predictions sorted by descending confidence.
    """
    boxes = raw.boxes
    scores = raw.scores
    classIds = raw.classIds

    numDets = boxes.shape[0]
    candidates: list[_Candidate] = []

    for i in range(numDets):
        cid = int(classIds[i].item())
        conf = float(scores[i].item())
        if conf < confidenceThreshold:
            continue
        candidates.append(
            _Candidate(
                box=boxes[i].clone(),
                predictions=[(cid, conf)],
                score=conf,
            )
        )

    # Sort candidates by leading prediction confidence descending.
    candidates.sort(key=lambda c: c.score, reverse=True)

    # Apply retention per candidate.
    retained: list[_Candidate] = []
    for cand in candidates:
        preds = sorted(cand.predictions, key=lambda p: p[1], reverse=True)
        if retentionMode == "ALL":
            kept = preds
        else:  # TOP_K
            kept = preds[:max(1, retentionK)]
        if not kept:
            continue
        retained.append(
            _Candidate(
                box=cand.box,
                predictions=kept,
                score=kept[0][1],
            )
        )
    retained.sort(key=lambda c: c.score, reverse=True)
    return retained

# ==================================================================================
def classAwareNMS(
    candidates: list[_Candidate],
    iouThreshold: float,
) -> list[_Candidate]:
    """Apply class-aware non-maximum suppression.

    Same-class overlapping detections are suppressed according to the IoU
    threshold. Different classes do not suppress one another solely because
    their boxes overlap.

    NMS uses the confidence score of each candidate's leading retained
    prediction. The highest-confidence candidate per class group is kept;
    lower-confidence same-class candidates with IoU >= threshold are removed.
    """
    if not candidates:
        return []

    # Candidates are already sorted by descending score.
    kept: list[_Candidate] = []
    suppressed = [False] * len(candidates)

    for i in range(len(candidates)):
        if suppressed[i]:
            continue
        kept.append(candidates[i])
        boxI = candidates[i].box
        # Suppress later same-class candidates that overlap above threshold.
        # A candidate's "class" for NMS is its leading prediction's classId.
        leadClassI = candidates[i].predictions[0][0]
        for j in range(i + 1, len(candidates)):
            if suppressed[j]:
                continue
            leadClassJ = candidates[j].predictions[0][0]
            if leadClassI != leadClassJ:
                continue
            if _iou(boxI, candidates[j].box) >= iouThreshold:
                suppressed[j] = True

    return kept

# ==================================================================================
def capDetections(
    candidates: list[_Candidate],
    maxDetections: int,
) -> list[_Candidate]:
    """Cap the number of detection records returned per frame.

    Does not cap the number of predictions within a detection. Retained
    records remain ordered by leading prediction confidence descending.
    """
    if maxDetections < 1:
        return list(candidates)
    return candidates[:maxDetections]

# ==================================================================================
def toDetectionTuples(
    candidates: list[_Candidate],
) -> list[tuple[Tensor, tuple[tuple[int, float], ...]]]:
    """Convert retained candidates to (box, predictions) tuples.

    predictions is a tuple of (classId, confidence) sorted descending by
    confidence.
    """
    result: list[tuple[Tensor, tuple[tuple[int, float], ...]]] = []
    for cand in candidates:
        preds = tuple(
            (cid, conf) for cid, conf in cand.predictions
        )
        result.append((cand.box, preds))
    return result
