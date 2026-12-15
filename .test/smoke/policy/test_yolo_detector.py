# ==================================================================================
"""YOLO detector adapter smoke tests."""

from __future__ import annotations

from typing import Any

import pytest

from fluxCore.policy.gameObject import ObjectDetection
from fluxCore.policy.gameObject.adapters.detector import (
    YoloDetectorConfig,
    YoloObjectDetector,
)


# ==================================================================================
class FakeBox:
    """Stand-in for a YOLO detection box."""

    def __init__(
        self,
        xyxy: tuple[float, float, float, float],
        conf: float,
        cls: int,
        track_id: int | None = None,
    ) -> None:
        self.xyxy = [list(xyxy)]
        self.conf = [float(conf)]
        self.cls = [int(cls)]
        self.id = [int(track_id)] if track_id is not None else None


# ==================================================================================
class FakeResult:
    """Stand-in for a YOLO Results object."""

    def __init__(self, boxes: list[FakeBox]) -> None:
        self.boxes = boxes


# ==================================================================================
class FakeModel:
    """Stand-in for a YOLO model with a track method."""

    def __init__(
        self,
        results: list[FakeResult] | None = None,
        names: dict[int, str] | None = None,
        error: Exception | None = None,
    ) -> None:
        self._results = results or []
        self.names = names or {}
        self.error = error
        self.calls: list[dict[str, Any]] = []

    def track(self, frame: Any, **kwargs: Any) -> list[FakeResult]:
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        return list(self._results)


# ==================================================================================
def makeConfig(**overrides: Any) -> YoloDetectorConfig:
    data = {
        "modelPath": "yolov8n.pt",
        "confidenceThreshold": 0.25,
        "iouThreshold": 0.45,
        "imageSize": 640,
        "device": "cpu",
        "maxDetections": 300,
    }
    data.update(overrides)
    return YoloDetectorConfig(**data)


# ==================================================================================
def makeDetector(
    results: list[FakeResult] | None = None,
    names: dict[int, str] | None = None,
    error: Exception | None = None,
    **configOverrides: Any,
) -> YoloObjectDetector:
    model = FakeModel(results=results, names=names, error=error)
    return YoloObjectDetector(config=makeConfig(**configOverrides), modelFactory=lambda _cfg: model)


# ==================================================================================
class FakeFrame:
    """Dummy frame exposing a valid shape attribute."""

    shape = (480, 640, 3)


# ==================================================================================
def test_detector_implements_interface() -> None:
    """YoloObjectDetector satisfies the iObjectDetector Protocol."""
    from fluxCore.types.interface.policy.gameObject import iObjectDetector

    detector = makeDetector()
    assert isinstance(detector, iObjectDetector)


# ==================================================================================
def test_valid_detection_output() -> None:
    """A valid model output produces ObjectDetection instances."""
    detector = makeDetector(
        results=[
            FakeResult(
                boxes=[
                    FakeBox(xyxy=(10.0, 20.0, 100.0, 200.0), conf=0.9, cls=0, track_id=5),
                    FakeBox(xyxy=(150.0, 30.0, 250.0, 180.0), conf=0.75, cls=2, track_id=7),
                ]
            )
        ],
        names={0: "person", 2: "car"},
    )

    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert len(results) == 2

    d1 = results[0]
    assert d1.trackId == "5"
    assert d1.boundingBox == (10.0, 20.0, 100.0, 200.0)
    assert d1.confidence == 0.9
    assert d1.metadata["detectorClassId"] == 0
    assert d1.metadata["detectorClassName"] == "person"

    d2 = results[1]
    assert d2.trackId == "7"
    assert d2.boundingBox == (150.0, 30.0, 250.0, 180.0)
    assert d2.confidence == 0.75
    assert d2.metadata["detectorClassId"] == 2
    assert d2.metadata["detectorClassName"] == "car"


# ==================================================================================
def test_empty_detection_output() -> None:
    """A model returning no detections yields an empty sequence."""
    detector = makeDetector(results=[FakeResult(boxes=[])])

    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert results == ()


# ==================================================================================
def test_missing_tracker_ids_are_handled() -> None:
    """Detections without tracker IDs get synthetic untracked IDs."""
    detector = makeDetector(
        results=[
            FakeResult(
                boxes=[FakeBox(xyxy=(10.0, 10.0, 50.0, 50.0), conf=0.8, cls=1, track_id=None)]
            )
        ],
        names={1: "dog"},
    )

    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert len(results) == 1
    assert results[0].trackId == "untracked-0"


# ==================================================================================
def test_bounding_box_clipped_to_frame() -> None:
    """Boxes outside frame dimensions are clipped."""
    detector = makeDetector(
        results=[
            FakeResult(
                boxes=[FakeBox(xyxy=(-10.0, -5.0, 700.0, 500.0), conf=0.9, cls=0)]
            )
        ],
        names={0: "person"},
    )

    frame = FakeFrame()  # 480x640
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert len(results) == 1
    d = results[0]
    # Clipped to [0, 640] x [0, 480]
    assert d.boundingBox == (0.0, 0.0, 640.0, 480.0)


# ==================================================================================
def test_confidence_converted_correctly() -> None:
    """Confidence values are preserved as floats."""
    detector = makeDetector(
        results=[FakeResult(boxes=[FakeBox(xyxy=(0.0, 0.0, 10.0, 10.0), conf=0.42, cls=0)])],
        names={0: "person"},
    )

    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert len(results) == 1
    assert results[0].confidence == 0.42


# ==================================================================================
def test_metadata_preserved() -> None:
    """Detector class id and name are stored in metadata."""
    detector = makeDetector(
        results=[FakeResult(boxes=[FakeBox(xyxy=(0.0, 0.0, 10.0, 10.0), conf=0.5, cls=3)])],
        names={3: "cell phone"},
    )

    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert len(results) == 1
    assert results[0].metadata["detectorClassId"] == 3
    assert results[0].metadata["detectorClassName"] == "cell phone"


# ==================================================================================
def test_model_inference_error_propagated() -> None:
    """Errors from the model runtime are propagated to the caller."""
    detector = makeDetector(error=RuntimeError("model failed"))

    frame = FakeFrame()
    with pytest.raises(RuntimeError, match="model failed"):
        detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")


# ==================================================================================
def test_injected_fake_runtime() -> None:
    """The adapter works with an injected fake model factory."""
    call_count = 0

    def fakeFactory(config: YoloDetectorConfig) -> FakeModel:
        nonlocal call_count
        call_count += 1
        return FakeModel(
            results=[FakeResult(boxes=[FakeBox(xyxy=(5.0, 5.0, 15.0, 15.0), conf=0.99, cls=0)])],
            names={0: "fake"},
        )

    detector = YoloObjectDetector(config=makeConfig(), modelFactory=fakeFactory)
    frame = FakeFrame()
    results = detector.detectAndTrack(frame=frame, screenId="s1", sessionId="sess")

    assert call_count == 1
    assert len(results) == 1
    assert results[0].metadata["detectorClassName"] == "fake"


# ==================================================================================
def test_config_validation() -> None:
    """Invalid configuration values raise ValueError."""
    with pytest.raises(ValueError, match="confidenceThreshold"):
        YoloDetectorConfig(modelPath="m.pt", confidenceThreshold=1.5)

    with pytest.raises(ValueError, match="iouThreshold"):
        YoloDetectorConfig(modelPath="m.pt", iouThreshold=-0.1)

    with pytest.raises(ValueError, match="modelPath"):
        YoloDetectorConfig(modelPath="")

    with pytest.raises(ValueError, match="imageSize"):
        YoloDetectorConfig(modelPath="m.pt", imageSize=0)

    with pytest.raises(ValueError, match="maxDetections"):
        YoloDetectorConfig(modelPath="m.pt", maxDetections=-1)
