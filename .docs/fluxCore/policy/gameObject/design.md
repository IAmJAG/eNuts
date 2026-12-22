# Game Object Detection Policy — Working Design

**Status:** Working design. This records the decisions reached so far; implementation names and internal decomposition remain provisional.

**Requirements:** [`requirements.md`](requirements.md)

## 1. Design boundary

The policy is a transformation boundary:

```text
Input tensor(s)  ->  GameObjectPolicy  ->  Detection result(s)
```

The policy knows only the supplied tensor and the detection result it must return. It does not know the source of the tensor, the identity or purpose of its caller, or what any consumer does with the result.

The design specifies the input contract, output contract, and minimum processing behavior needed to connect them. It does not prescribe an application architecture or broader ML system architecture.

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

These names and signatures are provisional. The batch API, return type, and frame-index convention should be checked against repository conventions before implementation.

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

One localized object is one `ObjectDetection`; alternative class hypotheses are stored in its `predictions` collection, not emitted as duplicate boxes.

## 4. Processing pipeline

The logical inference pipeline is:

1. Validate the input tensor.
2. Establish the internal batch shape, execution device, precision, and model input dimensions.
3. Run the detector.
4. Filter individual class predictions using the configured candidate confidence threshold.
5. Sort qualifying class predictions by descending confidence and apply the configured retention mode:
   - `ALL`: retain all predictions meeting the threshold.
   - `TOP_K`: retain at most K predictions meeting the threshold; K must be positive.
6. Discard a candidate detection when it has no retained class predictions.
7. Apply class-aware NMS using the configured IoU threshold. Different classes do not suppress one another solely because their boxes overlap.
8. Apply the configured maximum number of detection records per frame.
9. Reverse resize/letterbox transforms and express boxes as normalized XYXY coordinates relative to the original frame.
10. Assemble one result per input frame and preserve batch order.

The highest-confidence retained class prediction supplies the detection's ranking score. It is not a separate detection-confidence threshold. There is one configurable candidate confidence threshold, applied to class predictions, plus the configurable IoU threshold for NMS. The maximum-detections setting limits detection records, not the number of hypotheses within each record.

The initial preprocessing target is 640 × 384 (width × height), with aspect-ratio-preserving resize and letterbox padding. It remains subject to model compatibility and benchmark validation.

## 5. Runtime configuration

The following are runtime inference settings and should be changeable for subsequent frames without reloading or retraining the model:

- candidate confidence threshold;
- IoU threshold;
- maximum detections per frame;
- prediction retention mode (`ALL` or `TOP_K`);
- prediction retention K (positive and required only for `TOP_K`).

The operational inference failure threshold is also configurable and persistent. It is a recovery setting, distinct from detection filtering settings.

Model storage locations are configured separately under `eNutsConfiguration.sections.policies.gameObject`. Current and best model paths have been added to `config/eNuts/appconfig.json`; run categorization and naming are deferred until the training design.

## 6. Operational error handling

Invalid input is a caller/input error and is not included in the operational inference failure counter.

Each operational inference failure is caught and immediately reported with the project's global `warning(message, err=exception)` function, passing the original exception object through `err`. The failure counter increments for each such failure. A successful inference decrements the counter by one, with zero as its lower bound.

Processing continues while the counter is below the configured threshold. When the threshold is reached, inference is halted and a threshold exception is raised with the triggering inference exception preserved as its cause. The threshold-reaching failure is warned about before raising. Calls made after the policy has halted fail immediately without attempting another model inference.

The project's warning function logs a warning and does not itself terminate execution; it is therefore the required reporting mechanism for recoverable operational failures. Do not substitute error/fatal logging for these per-failure warnings.

The exact public exception type/name remains to be selected during implementation.

## 7. Performance direction

- Optimize the single-frame path for low latency; it is the default.
- Support BCHW processing when throughput matters more than waiting to accumulate a batch.
- Preserve input order in batch results.
- Do not promise a fixed FPS before benchmarking the selected model and runtime.

The discussed development environment (RTX 4060, 1920 × 1080 input, approximately 71 FPS source) is a benchmark scenario, not a guaranteed throughput target.

## 8. Decisions still open

- Exact public method names and signatures.
- Exact batch return type and frame-index convention.
- Concrete detector adapter and model runtime.
- Internal module/class decomposition.
- Exact public threshold exception class/name.
- Final preprocessing dimensions if validation shows that 640 × 384 is unsuitable.

Do not reopen settled behavior without implementation evidence or a newly identified constraint. In particular, multi-class output shape, candidate-threshold-before-retention ordering, `ALL`/`TOP_K` behavior, class-aware NMS, runtime detection settings, and operational warning/recovery behavior are agreed working requirements.

## 9. Explicit non-goals

This policy design does not define:

- any application or bot integration;
- downstream action or decision logic;
- tracking or cross-frame identity;
- OCR or text interpretation;
- packet/video transport;
- training workflows, model selection, training-run organization, model evolution, model lifecycle management, or GPU scheduling.

Those concerns must not leak into the policy's public contract.

---

**Change control:** Treat this as an evolving design. Revisit a decision when new information warrants it; update this document to reflect the current agreed direction rather than treating earlier proposals as permanent commitments.
