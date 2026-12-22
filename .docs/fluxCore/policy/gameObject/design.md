# Game Object Detection Policy — Working Design

**Status:** Working design. This is a starting point for implementation discussion, not a frozen architecture. Components, names, and decisions may be changed as the work progresses.

**Requirements:** [`requirements.md`](requirements.md)

## 1. Design boundary

The policy is a transformation boundary:

```text
Input tensor(s)  ->  GameObjectPolicy  ->  Detection result(s)
```

The policy knows only the supplied tensor and the detection result it must return. It does not know the source of the tensor, the identity or purpose of its caller, or what any consumer does with the result.

The design therefore specifies the input contract, output contract, and the minimum processing behavior needed to connect them. It does not prescribe an application architecture or broader ML system architecture.

## 2. Public input

The public input is a PyTorch tensor:

- RGB, channels-first;
- float32 in the range [0, 1];
- CHW for one frame or BCHW for a batch;
- positive, variable spatial dimensions;
- CPU or CUDA tensor, where supported by the available runtime.

A conceptual API for discussion is:

```python
class GameObjectPolicy:
    def processFrame(
        self, frame: torch.Tensor, frameIndex: int
    ) -> DetectionResult: ...

    def processBatch(
        self, frames: torch.Tensor, frameIndices: Sequence[int]
    ) -> tuple[DetectionResult, ...]: ...
```

These names and signatures are provisional. In particular, the batch API and how frame indices are supplied should be checked against the repository's conventions before implementation.

## 3. Public output

```python
@dataclass(frozen=True)
class ClassPrediction:
    classId: int
    confidence: float

@dataclass(frozen=True)
class BoundingBox:
    x1: float
    y1: float
    x2: float
    y2: float

@dataclass(frozen=True)
class ObjectDetection:
    boundingBox: BoundingBox
    predictions: tuple[ClassPrediction, ...]

@dataclass(frozen=True)
class DetectionResult:
    frameWidth: int
    frameHeight: int
    frameIndex: int
    detections: tuple[ObjectDetection, ...]
```

Output semantics:

- Each result describes one original input frame.
- Bounding boxes are normalized XYXY coordinates relative to that original frame.
- Each localized object has one box and one or more ranked class hypotheses.
- Class predictions and detections are ordered by descending confidence.
- A frame with no detections still returns a result with an empty detections collection.
- Batch results preserve input order.
- Class IDs are interpreted using the taxonomy metadata associated with the producing model; the result does not embed class names.

## 4. Processing responsibilities

The implementation must perform the following logical work. These responsibilities do not require one class or module each; module boundaries should be chosen only when implementation complexity warrants them.

1. **Validate input:** tensor rank, channel count, dtype, range, dimensions, and device.
2. **Prepare input:** establish batch shape, execution device, model-compatible precision, and model input dimensions.
3. **Detect:** invoke the selected object-detection model.
4. **Filter and suppress:** apply confidence filtering and class-aware NMS while retaining the agreed alternative class hypotheses.
5. **Restore coordinates:** reverse resize/letterbox transforms and express boxes in original-frame normalized XYXY coordinates.
6. **Assemble output:** produce one result per frame with the required metadata and ordering.

The initial preprocessing target under consideration is 640 × 384 (width × height), with aspect-ratio-preserving resize and letterbox padding. This remains subject to model compatibility and benchmark validation.

## 5. Open design decisions

The following are intentionally not fixed by this document:

- exact public method names and signatures;
- exact batch return type and frame-index convention;
- concrete detector adapter and model runtime;
- exact multi-hypothesis candidate-retention algorithm;
- internal module/class decomposition;
- exact error representation and how callers observe processing failures;
- preprocessing target if validation shows that 640 × 384 is unsuitable.

Resolve these as implementation evidence becomes available. Do not add abstractions solely to anticipate hypothetical future requirements.

## 6. Explicit non-goals

This policy design does not define:

- any application or bot integration;
- downstream action or decision logic;
- tracking or cross-frame identity;
- OCR or text interpretation;
- packet/video transport;
- training workflows, model selection, model persistence, or GPU scheduling.

Those concerns must not leak into the policy's public contract.

---

**Change control:** Treat this as an evolving design. Revisit any decision when new information warrants it; update the document to reflect the current agreed direction rather than treating earlier proposals as permanent commitments.
