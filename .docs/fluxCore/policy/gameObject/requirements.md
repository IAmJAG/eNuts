# Game Object Detection Policy — Requirements

**Status:** Working requirements. The contract and design may be revised as implementation and validation progress.

This document defines the boundary of the game-object detection policy. The policy accepts image tensors and returns frame-local object detections. It has no knowledge of who supplies the tensors or what consumes the results.

## 1. Policy boundary

The policy's concern is limited to:

- the input tensor contract;
- the detection output contract;
- the behavior necessary to transform valid inputs into valid outputs.

The policy does not know about an application, bot, game-control flow, screen/session ownership, packet transport, or downstream decisions. It does not interpret detection results or decide what should happen next.

Training workflows, model selection, model persistence, GPU scheduling, and other ML infrastructure are separate concerns. They may provide or operate the model used by inference, but they are not part of this policy contract.

## 2. Input contract

The public input is a PyTorch tensor with:

- RGB channel order;
- `float32` data type, normalized to `[0, 1]`;
- channels-first layout;
- CHW for one frame and BCHW for a batch;
- variable, positive height and width;
- CPU or CUDA device support, subject to runtime availability.

The implementation validates rank, channel count, dimensions, dtype, value range, and device compatibility. A CHW tensor represents one frame; BCHW represents an ordered batch of frames.

## 3. Input processing behavior

The implementation may perform internal preprocessing without changing the public input contract. The current working baseline is:

1. Validate the tensor.
2. Normalize a CHW input to an internal one-frame batch.
3. Move data to the selected execution device when required.
4. Resize while preserving aspect ratio and letterbox to the configured model input dimensions.
5. Use a model-compatible precision.
6. Run object detection.
7. Apply confidence filtering and class-aware non-maximum suppression (NMS).
8. Restore boxes to original-frame coordinates.
9. Normalize coordinates against the original frame dimensions.
10. Construct one result per input frame.

The initial model input target is **640 × 384 (width × height)**, subject to model/runtime compatibility validation. It is a configurable implementation choice, not a fixed property of the public policy input.

## 4. Detection output contract

A valid input frame produces one result, including when no objects are detected.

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

Contract requirements:

- `frameWidth` and `frameHeight` describe the original input frame.
- `frameIndex` identifies the input frame; it is supplied by the caller and does not imply persistent identity.
- Boxes use normalized XYXY coordinates in the original frame coordinate space. Each coordinate is in `[0, 1]`; the first point is top-left and the second is bottom-right.
- One detection represents one localized object and contains one bounding box.
- One detection may contain multiple alternative class predictions.
- Each prediction contains an integer `classId` and confidence in `[0, 1]`.
- Predictions are sorted by descending confidence. Detections are sorted by the confidence of their leading prediction, descending.
- Class names are not repeated in each detection. Integer IDs are interpreted using taxonomy metadata associated with the model that produced the result.
- A valid frame with no detections returns an empty detections collection.
- A batch returns one result per input frame, in input order, with the corresponding frame index.

Alternative class hypotheses belong to one detection; they must not be represented as duplicate boxes.

## 5. Taxonomy interpretation

Class IDs are positional integers with an explicit ordered mapping in model metadata.

- Preserve an ID when the same class changes visual appearance.
- Assign a new ID to a newly introduced class.
- The class count and taxonomy may change over time.
- Results must be interpreted against the taxonomy metadata belonging to the model that produced them.

The policy exposes class IDs and confidence values. It does not assign application meaning to class names or predictions.

## 6. Runtime detection settings

The following inference settings are configurable and affect subsequent processing without changing the public tensor or result structures:

- confidence threshold;
- IoU threshold for NMS;
- maximum number of returned detections.

NMS is class-aware: overlap between different classes must not by itself cause one class to suppress another.

The exact rule for retaining alternative class hypotheses (for example, top-K or all hypotheses above a candidate threshold) remains open and must be specified and tested before implementation is considered complete.

## 7. Error behavior

Invalid caller input must be reported as an input error and must not be confused with an operational inference failure.

Operational inference errors must be reported. The current recovery requirement is a configurable persistent error threshold: failures increase an error counter, successful processing decreases it by one (minimum zero), and reaching the threshold stops the inference routine with a reported reason. The exact error representation and public failure API remain to be designed.

## 8. Performance and validation

The initial use case is low-latency processing of live frames. Single-frame processing is the default path; batch processing is supported when throughput is more important than batch wait latency.

The discussed development environment is an NVIDIA GeForce RTX 4060 with 1920 × 1080 input at approximately 71 FPS. These are benchmark conditions, not a guaranteed throughput requirement.

Validate at least:

1. CHW and BCHW input handling.
2. RGB, float32, normalized range, variable dimensions, and CPU/CUDA behavior.
3. 640 × 384 model-input compatibility and preprocessing correctness.
4. Original-frame normalized XYXY coordinates.
5. Empty results and batch ordering.
6. Multiple class hypotheses and class-aware NMS.
7. Runtime setting changes and error behavior.
8. End-to-end single-frame latency and batch throughput.

## 9. Explicit exclusions

- Application, bot, or game-control logic.
- Screen/session ownership or application state.
- Tracking IDs, trajectories, or cross-frame object identity.
- OCR and text/content interpretation.
- Packet handling and video transport.
- Training orchestration, model evolution, GPU scheduling, and model lifecycle management as policy responsibilities.

---

**Change control:** These requirements are a working contract, not a frozen architecture. Review and revise decisions when implementation evidence or new constraints justify a change. Update this document when the agreed public input/output contract changes.
