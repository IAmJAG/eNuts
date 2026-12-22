# ==================================================================================
# Detector adapter boundary.
#
# The GameObjectPolicy depends only on the Detector protocol. Concrete detector
# implementations (YOLO26, fake/test models) satisfy the protocol and are
# injected at construction time. This keeps YOLO26 internals out of the public
# result contract.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from dataclasses import dataclass
from typing import Protocol, runtime_checkable

# ==================================================================================
import torch

# ==================================================================================
from torch import Tensor

# ==================================================================================

# ==================================================================================
@dataclass(frozen=True)
class RawDetection:
    """Detector-native output for one candidate detection.

    This is the contract between a concrete detector and the policy adapter.
    The adapter converts RawDetection instances into eNuts public result types.

    Attributes:
        boxes: tensor of shape (N, 4) with XYXY coordinates in the model's
            native coordinate space (e.g. resized/letterboxed input space).
        scores: tensor of shape (N,) with detection confidence in [0, 1].
        classIds: tensor of shape (N,) with integer class IDs.
    """

    boxes: Tensor
    scores: Tensor
    classIds: Tensor

# ==================================================================================
@runtime_checkable
class Detector(Protocol):
    """Protocol for an object-detection model adapter.

    Implementations own preprocessing-to-model-input, inference, and
    postprocessing-from-model-output. They return RawDetection instances in
    the model's native coordinate space; the policy adapter handles letterbox
    reversal and normalization to the original frame.
    """

    def infer(self, batch: Tensor) -> list[RawDetection]:
        """Run detection on a BCHW float32 RGB tensor in [0, 1].

        Returns one RawDetection per input frame, in input order.
        """
        ...

    @property
    def numClasses(self) -> int:
        """Number of classes the model can detect."""
        ...

    @property
    def device(self) -> torch.device:
        """Execution device of the model."""
        ...

    @property
    def inputWidth(self) -> int:
        """Model input width (preprocessing target)."""
        ...

    @property
    def inputHeight(self) -> int:
        """Model input height (preprocessing target)."""
        ...

# ==================================================================================
class FakeDetector:
    """Deterministic fake detector for tests that must not depend on a real
    model or GPU availability.

    The detector is configured with a fixed set of RawDetection outputs per
    frame index. It is used to exercise the policy adapter, preprocessing,
    filtering, retention, NMS, and operational behavior without a real model.
    """

    def __init__(
        self,
        outputs: dict[int, list[RawDetection]] | None = None,
        numClasses: int = 80,
        device: str | torch.device = "cpu",
        inputWidth: int = 640,
        inputHeight: int = 384,
        failOnFrame: set[int] | None = None,
        failureException: Exception | None = None,
    ) -> None:
        self._outputs: dict[int, list[RawDetection]] = outputs or {}
        self._numClasses = numClasses
        self._device = torch.device(device)
        self._inputWidth = inputWidth
        self._inputHeight = inputHeight
        self._failOnFrame = set(failOnFrame or set())
        self._failureException = failureException or RuntimeError(
            "simulated detector failure"
        )
        self.inferCallCount = 0
        self.lastBatch: Tensor | None = None

    @property
    def numClasses(self) -> int:
        return self._numClasses

    @property
    def device(self) -> torch.device:
        return self._device

    @property
    def inputWidth(self) -> int:
        return self._inputWidth

    @property
    def inputHeight(self) -> int:
        return self._inputHeight

    def infer(self, batch: Tensor) -> list[RawDetection]:
        self.inferCallCount += 1
        self.lastBatch = batch
        batchSize = batch.shape[0]
        results: list[RawDetection] = []
        for i in range(batchSize):
            frameIndex = i
            if frameIndex in self._failOnFrame:
                raise self._failureException
            results.append(self._outputs.get(frameIndex, []))
        return results

# ==================================================================================
def makeRawDetection(
    boxes: list[list[float]],
    scores: list[float],
    classIds: list[int],
) -> RawDetection:
    """Build a RawDetection from plain Python lists (test helper)."""
    return RawDetection(
        boxes=torch.tensor(boxes, dtype=torch.float32),
        scores=torch.tensor(scores, dtype=torch.float32),
        classIds=torch.tensor(classIds, dtype=torch.int64),
    )
