# Game Object Detection Policy — Requirements

**Status:** Agreed requirements; implementation and model compatibility still require validation.

**Related source area:** `src/fluxCore/policy/gameObject/`

This document records the requirements agreed during the game-object detector design discussion. It describes the intended target, not a claim that the current implementation already satisfies it.

## 1. Purpose

The policy accepts game-screen frames and returns localized objects with one or more possible class predictions. The initial implementation prioritizes low-latency detection and a straightforward build. The bot consumes detections from the current frame and does not require persistent object identities.

## 2. System boundaries

The ML work has three primary concerns:

1. **Policy:** model-independent input/output contract and the meaning of predictions.
2. **Training:** dataset preparation, training, evaluation, and model selection.
3. **Inference:** device selection, preprocessing, model execution, post-processing, and result construction.

Supporting ML infrastructure includes configuration, model initialization and persistence, best-model tracking, and GPU scheduling.

The policy does not own packet/transport handling, OCR or text interpretation, bot decision-making, or object tracking. A quest icon is an ordinary visual object class; changing text/content is outside this policy and any OCR is downstream.

## 3. Input contract

### 3.1 Tensor representation

The public input is a PyTorch tensor with:

- RGB channel order.
- `float32` data type, normalized to `[0, 1]`.
- Channels-first layout.
- CHW for one frame and BCHW for a batch.
- Variable, positive height and width.

Both CPU and CUDA tensors must be supported. At initialization, detect CUDA availability and select the execution device; CPU execution remains supported when CUDA is unavailable. Validate rank, channel count, dimensions, dtype, value range, and device compatibility. Invalid caller input is reported as an input error and does not increment the inference runtime error counter.

### 3.2 Batches and latency

Support both single-frame and batch inputs. The live video path defaults to single-frame inference because low response latency for the current frame is more important than aggregate throughput. Batch inference is available for workloads that can tolerate batch waiting and benefit from throughput; it must not impose batching delay on the normal live path.

Each frame in a batch produces its own `DetectionResult` with its own `frameIndex`. A batch result is an ordered collection of per-frame results.

## 4. Internal inference processing

Preprocessing is internal to inference and does not change the public input contract. The expected sequence is:

1. Validate the input tensor.
2. Add an internal batch dimension for CHW input; preserve BCHW order.
3. Transfer to the selected execution device when necessary.
4. Resize each frame while preserving aspect ratio.
5. Letterbox-pad to the configured model input dimensions.
6. Select a model-compatible precision. FP16 may be used on compatible CUDA hardware; CPU inference initially uses FP32.
7. Run model inference.
8. Apply confidence filtering and class-aware non-maximum suppression (NMS).
9. Reverse resize/padding transforms to map boxes to the original frame.
10. Normalize coordinates against original frame dimensions and construct per-frame results.

### 4.1 Initial model input dimensions

The agreed initial target is **640 × 384 (width × height)**, subject to confirming that the selected model and training pipeline support it. Target dimensions are configurable, not hard-coded policy assumptions. Model metadata must record the target dimensions and all preprocessing parameters that affect model interpretation. Training and inference must use matching preprocessing.

This is an initial baseline, not a guaranteed accuracy or performance result; benchmark it.

## 5. Detection result contract

A valid frame always produces a result, including an empty detections collection when nothing is detected.

Conceptual structure:

```python
DetectionResult(
    frameWidth: int,
    frameHeight: int,
    frameIndex: int,
    detections: list[ObjectDetection],
)

ObjectDetection(
    boundingBox: BoundingBox,
    predictions: list[ClassPrediction],
)

ClassPrediction(
    classId: int,
    confidence: float,
)

BoundingBox(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
)
```

Requirements:

- Width and height describe the original input frame.
- `frameIndex` identifies the source frame; batched frames have distinct indices.
- Boxes use normalized XYXY coordinates in the original frame's coordinate space, with each coordinate in `[0, 1]`. `(x1, y1)` is top-left and `(x2, y2)` bottom-right.
- One detection represents one localized object and has one box.
- A detection may contain multiple class hypotheses. Each has an integer `classId` and confidence in `[0, 1]`.
- Class hypotheses are sorted by descending confidence. Detections are sorted by their leading prediction's confidence, descending.
- Class names are not repeated in each detection; consumers resolve IDs through model taxonomy metadata.
- Return detections surviving configured filtering and limits. Consumer-specific class filtering belongs to the consumer.
- Alternative hypotheses must not be represented as duplicate detections with duplicated boxes. Retaining alternatives supports later failure review and positive/negative dataset feedback.

## 6. Taxonomy and model metadata

Class IDs are positional integers with an explicit ordered mapping in model metadata.

- Metadata maps each ID to its class identity/name and relevant description.
- Preserve an ID when the same class changes visual appearance.
- Assign a new ID to a newly introduced class.
- The taxonomy and class count may change as the game is updated.
- Record taxonomy version/fingerprint, class count, ordered ID mapping, model architecture/version, checkpoint version, input dimensions, and preprocessing specification.
- Taxonomy changes must not automatically require discarding all learned weights. Training/model migration should preserve compatible parameters where technically possible, adapt the detection head for class additions/removals/reordering, and fine-tune against the updated dataset.
- Embedding-based taxonomy is not part of this initial design.

## 7. Runtime inference configuration

The following settings are runtime-adjustable and affect subsequent frames without model reload or retraining:

- **Confidence threshold:** minimum confidence for retaining a class hypothesis/detection.
- **IoU threshold:** threshold used by NMS.
- **Maximum detections:** configurable upper bound; default to the maximum supported by the selected model/inference implementation, not an unnecessarily small application-level cap.

NMS is **class-aware**: overlapping detections from different classes must not suppress one another solely because their boxes overlap.

A frame already being processed uses a consistent snapshot of settings; updates apply to subsequent frames.

The exact multi-label candidate-retention policy (for example, top-K hypotheses or all hypotheses above a candidate threshold) must be explicit and tested. It must preserve meaningful alternative class hypotheses. This is an implementation validation item, not a settled numerical setting.

## 8. Error handling and recovery

The inference runtime reports operational errors and maintains an error counter.

- The maximum tolerated error count is configurable through a persistent configuration file, not only a hard-coded constant.
- An operational inference failure increments the counter.
- A successfully processed frame decreases the counter by one, never below zero.
- When the counter reaches the configured threshold, stop the inference routine and report the stop reason.
- Caller input validation errors are reported but do not increment the operational error counter.
- The persistent configuration must provide a valid threshold and a defined default when no user value has been stored. Exact filename/schema is an implementation detail.

Example: `0 → failure → 1 → failure → 2 → success → 1 → success → 0`.

## 9. GPU scheduling and process ownership

Training and inference run in the same dedicated ML worker process and are mutually exclusive GPU workloads.

- Training must not use the GPU while inference owns it, and vice versa.
- The scheduler coordinates GPU ownership and transitions; it does not schedule CUDA kernels.
- During inference, candidate samples (such as low-confidence detections or user-reported misclassifications) may be collected and queued for later review/training.
- Actual GPU training starts only after inference stops and the scheduler grants training ownership.
- Do not swap models during an active inference stream. Load/select the best model at a safe transition between inference sessions or phases.

## 10. Performance and operating context

The target use case is live game-screen video. The discussed development environment is an NVIDIA GeForce RTX 4060, a 1920 × 1080 screen, and a game rate of approximately 71 FPS (about 14.1 ms per frame). These are test-environment facts, not a guaranteed detector throughput requirement.

Benchmark end-to-end latency and throughput, including preprocessing, transfers, model execution, post-processing, and result construction. The initial priority is fast, practical detection with a simple implementation. A fixed 120 FPS guarantee is not part of this specification.

## 11. Explicit exclusions

- Tracking IDs, trajectories, track lifecycle, or cross-frame identity persistence.
- OCR and text/content interpretation.
- Packet handling and video transport.
- Bot policy or decision logic.
- Evolutionary/population-based model selection.
- Combining arbitrary model weights.

## 12. Validation before implementation is considered complete

1. Confirm the selected YOLO model supports 640 × 384 without silently changing effective dimensions.
2. Define and test multi-class hypothesis retention and its interaction with confidence filtering and class-aware NMS.
3. Establish the implementation's maximum supported detection count and use it as the default maximum.
4. Benchmark single-frame latency and batch throughput on target hardware.
5. Verify training and inference use identical resize, letterbox, normalization, and channel-order conventions.
6. Verify error-counter behavior and scheduler ownership transitions under success, operational failure, and threshold-stop scenarios.

---

**Change control:** This document records decisions made during the detector policy design conversation. Changes to the public input/output contract or scope should be reflected here before implementation changes are treated as authoritative.
