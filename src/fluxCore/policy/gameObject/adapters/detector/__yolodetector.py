# ==================================================================================
from __future__ import annotations

from typing import Any, Sequence

from fluxCore.policy.gameObject import ObjectDetection
from fluxCore.policy.gameObject.adapters.detector.__yolodetectorconfig import (
    YoloDetectorConfig,
)
from fluxCore.types.interface.policy.gameObject import iObjectDetector, iObjectDetection


# ==================================================================================
class YoloObjectDetector(iObjectDetector):
    """Concrete YOLO-based object detector satisfying the iObjectDetector contract.

    The model runtime is injected through an optional factory so tests can use a
    fake model without downloading Ultralytics weights.  When no factory is
    supplied, the adapter lazily imports ``ultralytics`` and loads a real model.
    """

    def __init__(
        self,
        config: YoloDetectorConfig,
        modelFactory: Any | None = None,
    ) -> None:
        self._config = config
        self._modelFactory = modelFactory
        self._model: Any | None = None

    def _getModel(self) -> Any:
        if self._model is None:
            if self._modelFactory is not None:
                self._model = self._modelFactory(self._config)
            else:
                from ultralytics import YOLO

                self._model = YOLO(self._config.modelPath)

        return self._model

    def _clipBox(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        frameWidth: int,
        frameHeight: int,
    ) -> tuple[float, float, float, float]:
        x1 = max(0.0, min(float(x1), float(frameWidth)))
        y1 = max(0.0, min(float(y1), float(frameHeight)))
        x2 = max(0.0, min(float(x2), float(frameWidth)))
        y2 = max(0.0, min(float(y2), float(frameHeight)))
        return (x1, y1, x2, y2)

    def _className(self, model: Any, classId: int) -> str:
        if hasattr(model, "names"):
            names = model.names
            if isinstance(names, dict):
                return str(names.get(classId, str(classId)))
            if isinstance(names, (list, tuple)):
                if 0 <= classId < len(names):
                    return str(names[classId])
        return str(classId)

    def detectAndTrack(
        self, frame: Any, screenId: str, sessionId: str
    ) -> Sequence[iObjectDetection]:
        """Run YOLO detection and tracking on a frame.

        Returns a sequence of normalized ``ObjectDetection`` instances.  Returns
        an empty sequence when no objects are detected.
        """
        model = self._getModel()

        lFrameHeight = 0
        lFrameWidth = 0
        lShape = getattr(frame, "shape", None)
        if lShape is not None and len(lShape) >= 2:
            lFrameHeight = int(lShape[0])
            lFrameWidth = int(lShape[1])

        lResults = model.track(
            frame,
            conf=self._config.confidenceThreshold,
            iou=self._config.iouThreshold,
            imgsz=self._config.imageSize,
            device=self._config.device,
            max_det=self._config.maxDetections,
            tracker=self._config.trackerConfig,
            classes=self._config.classes,
            verbose=False,
        )

        lDetections: list[ObjectDetection] = []

        for lResult in lResults:
            lBoxes = getattr(lResult, "boxes", None)
            if lBoxes is None or len(lBoxes) == 0:
                continue

            lXyxy = lBoxes.xyxy
            lConf = lBoxes.conf
            lCls = lBoxes.cls
            lTrackIds = getattr(lBoxes, "id", None)

            lCount = len(lXyxy)
            for lIndex in range(lCount):
                lX1, lY1, lX2, lY2 = [
                    float(v) for v in lXyxy[lIndex]
                ]
                lConfidence = float(lConf[lIndex])
                lClassId = int(lCls[lIndex]) if lCls is not None else -1

                if lTrackIds is not None:
                    lTrackId = str(int(lTrackIds[lIndex]))
                else:
                    lTrackId = f"untracked-{lIndex}"

                if lFrameWidth > 0 and lFrameHeight > 0:
                    lX1, lY1, lX2, lY2 = self._clipBox(
                        lX1, lY1, lX2, lY2, lFrameWidth, lFrameHeight
                    )

                if lX2 <= lX1 or lY2 <= lY1:
                    continue

                lDetection = ObjectDetection(
                    trackId=lTrackId,
                    boundingBox=(lX1, lY1, lX2, lY2),
                    confidence=lConfidence,
                    metadata={
                        "detectorClassId": lClassId,
                        "detectorClassName": self._className(model, lClassId),
                    },
                )
                lDetections.append(lDetection)

        return lDetections
