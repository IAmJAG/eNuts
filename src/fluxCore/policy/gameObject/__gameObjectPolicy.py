# ==================================================================================
# GameObjectPolicy: the eNuts game-object detection policy adapter.
#
# Accepts image tensors (CHW / BCHW) and returns public DetectionResult
# structures. Detector internals (YOLO26 or otherwise) are hidden behind the
# Detector protocol; all YOLO26-specific output formats are converted inside
# this class.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Sequence

# ==================================================================================
import torch

# ==================================================================================
from torch import Tensor

# ==================================================================================
from .__detectionSemantics import (
    RetentionMode,
    capDetections,
    classAwareNMS,
    filterAndRetain,
    toDetectionTuples,
)
from .__detectorAdapter import Detector, RawDetection
from .__exceptions import (
    GameObjectHaltedError,
    GameObjectInferenceError,
    GameObjectInputError,
)
from .__operational import OperationalTracker
from .__preprocessing import preprocessBatch, restoreBoxes
from .__resultTypes import (
    BoundingBox,
    ClassPrediction,
    DetectionResult,
    ObjectDetection,
)
from .__runtimeConfig import GameObjectRuntimeConfig


# ==================================================================================
class GameObjectPolicy:
    """Game-object detection policy.

    Public contract:
      - processFrame(frame: Tensor, frameIndex: int) -> DetectionResult
      - processBatch(frames: Tensor, frameIndices: Sequence[int]) -> tuple[DetectionResult, ...]

    The policy owns input validation, preprocessing, detection semantics,
    coordinate restoration, and operational failure tracking. It does not own
    the model, video transport, tracking, OCR, or training.
    """

    # ------------------------------------------------------------------ init
    def __init__(
        self,
        detector: Detector,
        config: GameObjectRuntimeConfig | None = None,
    ) -> None:
        self._detector = detector
        self._config = config or GameObjectRuntimeConfig()
        self._tracker = OperationalTracker(
            self._config.operationalFailureThreshold
        )

    # ------------------------------------------------------------------ properties
    @property
    def detector(self) -> Detector:
        return self._detector

    @property
    def config(self) -> GameObjectRuntimeConfig:
        return self._config

    @property
    def failureCount(self) -> int:
        return self._tracker.failureCount

    @property
    def isHalted(self) -> bool:
        return self._tracker.isHalted

    # ------------------------------------------------------------------ public API
    def processFrame(
        self, frame: Tensor, frameIndex: int
    ) -> DetectionResult:
        """Process a single CHW frame and return one DetectionResult."""
        self._tracker.checkHalted()
        batch, indices = self._normalizeToBatch(frame, [frameIndex])
        results = self._processBatchInternal(batch, indices)
        return results[0]

    def processBatch(
        self, frames: Tensor, frameIndices: Sequence[int]
    ) -> tuple[DetectionResult, ...]:
        """Process a BCHW batch and return one DetectionResult per frame,
        preserving input order."""
        self._tracker.checkHalted()
        batch, indices = self._normalizeToBatch(frames, list(frameIndices))
        results = self._processBatchInternal(batch, indices)
        return tuple(results)

    def updateConfig(self, config: GameObjectRuntimeConfig) -> None:
        """Replace runtime settings. Affects subsequent inference only.

        Does not require model reload or retraining.
        """
        self._config = config
        self._tracker = OperationalTracker(
            self._config.operationalFailureThreshold
        )

    def reset(self) -> None:
        """Reset operational failure tracking and clear the halt state."""
        self._tracker.reset()

    # ------------------------------------------------------------------ internal
    def _normalizeToBatch(
        self,
        frameOrFrames: Tensor,
        frameIndices: list[int],
    ) -> tuple[Tensor, list[int]]:
        """Validate input and normalize CHW -> BCHW.

        Returns (BCHW tensor, list of frame indices aligned to batch dim).
        Raises GameObjectInputError for invalid input.
        """
        if not isinstance(frameOrFrames, Tensor):
            raise GameObjectInputError(
                "Input must be a torch.Tensor"
            )

        tensor = frameOrFrames
        if tensor.dim() == 3:
            # CHW -> BCHW (batch of 1)
            tensor = tensor.unsqueeze(0)
            if len(frameIndices) != 1:
                raise GameObjectInputError(
                    "CHW input requires exactly one frame index"
                )
        elif tensor.dim() != 4:
            raise GameObjectInputError(
                f"Expected CHW (3 dims) or BCHW (4 dims), got "
                f"{tensor.dim()} dims"
            )
        elif len(frameIndices) != tensor.shape[0]:
            raise GameObjectInputError(
                f"frameIndices length ({len(frameIndices)}) does not match "
                f"batch size ({tensor.shape[0]})"
            )

        self._validateInput(tensor)
        return tensor, list(frameIndices)

    def _validateInput(self, frames: Tensor) -> None:
        """Validate rank, channels, dtype, value range, spatial dims, device.

        Invalid input raises GameObjectInputError (not an operational failure).
        """
        if frames.dim() != 4:
            raise GameObjectInputError(
                f"Expected BCHW tensor, got {frames.dim()} dims"
            )

        batchSize, channels, height, width = frames.shape
        del batchSize
        if channels != 3:
            raise GameObjectInputError(
                f"Expected 3 channels (RGB), got {channels}"
            )
        if height <= 0 or width <= 0:
            raise GameObjectInputError(
                f"Invalid spatial dimensions: W={width}, H={height}"
            )

        if frames.dtype != torch.float32:
            raise GameObjectInputError(
                f"Expected float32 dtype, got {frames.dtype}"
            )

        # Value range [0, 1]. Check on CPU to avoid device sync issues.
        flat = frames.detach().cpu().reshape(-1)
        minVal = float(flat.min().item())
        maxVal = float(flat.max().item())
        if minVal < 0.0 or maxVal > 1.0:
            raise GameObjectInputError(
                f"Values must be in [0, 1], got min={minVal}, max={maxVal}"
            )

        # Device compatibility: must be CPU or a supported CUDA device.
        device = frames.device
        if device.type not in ("cpu", "cuda"):
            raise GameObjectInputError(
                f"Unsupported device: {device}"
            )
        if device.type == "cuda" and not torch.cuda.is_available():
            raise GameObjectInputError(
                "CUDA tensor supplied but CUDA is not available"
            )

    def _processBatchInternal(
        self,
        batch: Tensor,
        frameIndices: list[int],
    ) -> list[DetectionResult]:
        """Core inference pipeline. Assumes input already validated and halted
        state already checked."""
        targetW = self._detector.inputWidth
        targetH = self._detector.inputHeight

        # Preprocess (letterbox) on the input device -> uniform model input
        # + restore info per frame.
        modelInput, restoreInfos = preprocessBatch(
            batch, targetW, targetH
        )

        # Move model input to the detector's execution device.
        modelInput = modelInput.to(self._detector.device)

        # Run detector.
        try:
            rawDetections = self._detector.infer(modelInput)
        except Exception as exc:  # noqa: BLE001 - operational failure
            self._tracker.recordFailure(exc)
            raise GameObjectInferenceError(
                f"GameObjectPolicy inference failed: {exc}"
            ) from exc

        # One result per frame.
        results: list[DetectionResult] = []
        for i in range(batch.shape[0]):
            raw = rawDetections[i]
            restore = restoreInfos[i]
            frameIndex = frameIndices[i]
            origW = restore.originalWidth
            origH = restore.originalHeight

            # Detection semantics in model-input space.
            candidates = filterAndRetain(
                raw,
                self._config.candidateConfidenceThreshold,
                self._config.retentionMode,
                self._config.retentionK,
            )
            candidates = classAwareNMS(
                candidates, self._config.iouThreshold
            )
            candidates = capDetections(
                candidates, self._config.maxDetections
            )
            detectionTuples = toDetectionTuples(candidates)

            # Restore coordinates and normalize to original frame.
            # Boxes may be on the detector device; move to CPU for .item().
            detections: list[ObjectDetection] = []
            for boxTensor, preds in detectionTuples:
                restored = restoreBoxes(
                    boxTensor.cpu().unsqueeze(0), restore
                )[0]
                bbox = BoundingBox(
                    x1=float(restored[0].item()),
                    y1=float(restored[1].item()),
                    x2=float(restored[2].item()),
                    y2=float(restored[3].item()),
                )
                predictionObjs = tuple(
                    ClassPrediction(classId=cid, confidence=conf)
                    for cid, conf in preds
                )
                detections.append(
                    ObjectDetection(
                        boundingBox=bbox,
                        predictions=predictionObjs,
                    )
                )

            # Build result.
            results.append(
                DetectionResult(
                    frameWidth=origW,
                    frameHeight=origH,
                    frameIndex=frameIndex,
                    detections=tuple(detections),
                )
            )

        # Successful inference: decrement failure counter.
        self._tracker.recordSuccess()
        return results
