# Screen Object Policy — Technical Design

**Status:** Proposed design derived from the agreed requirements. This document is a design target; the current source implementation has not yet been migrated to it.

**Requirements:** [`requirements.md`](requirements.md)

**Source area:** `src/fluxCore/policy/gameObject/`

## 1. Design goals

1. Accept RGB `float32` PyTorch tensors in CHW or BCHW layout, normalized to `[0, 1]`.
2. Return frame-local object detections with normalized boxes and ranked alternative class hypotheses.
3. Keep the live path low-latency and avoid cross-frame identity or tracking state.
4. Keep the policy independent of the concrete detector implementation and model file format.
5. Make training and inference share one ML worker and one explicit GPU-ownership scheduler.
6. Keep the first implementation small: one supported YOLO adapter, one inference pipeline, and explicit model metadata/configuration.

## 2. Architectural overview

```text
                         Application / Bot
                                |
                                | frame tensor
                                v
                     GameObjectPolicy (public API)
                                |
                                v
                    GameObjectPolicyCore (orchestrator)
                                |
             +------------------+-------------------+
             |                  |                   |
             v                  v                   v
       InputValidator      InferenceConfig      ModelManager
             |                                      |
             v                                      v
       Preprocessor --------------------------> DetectorAdapter
             |                                      |
             |                                  raw predictions
             |                                      |
             +------------------+-------------------+
                                v
                        Postprocessor
                  (filter, class-aware NMS,
                   coordinate restoration,
                    hypothesis ordering)
                                |
                                v
                       DetectionResult(s)
```

The ML worker owns the policy runtime, training runtime, model manager, candidate-sample queue, and GPU scheduler. Training and inference are mutually exclusive GPU owners. The policy itself does not start training or decide bot actions.

## 3. Component responsibilities

| Component | Responsibility | Owns state? |
|---|---|---|
| `GameObjectPolicy` | Stable public facade; accepts a frame/batch and returns corresponding result(s). | Minimal immutable references only |
| `GameObjectPolicyCore` | Coordinates validation, preprocessing, model execution, postprocessing, and result assembly. | Current model/config references; no cross-frame object state |
| `InputValidator` | Validates rank, channels, dtype, range, positive dimensions, and supported device. | No |
| `FramePreprocessor` | Device transfer, CHW-to-BCHW normalization of shape, resize/letterbox, precision preparation, and transform bookkeeping. | No cross-frame state |
| `iObjectDetector` | Model-adapter contract for executing inference on prepared tensor batches. | Adapter may own loaded model |
| `YoloObjectDetector` | Concrete YOLO runtime adapter; loads/invokes the selected model and exposes raw prediction candidates. | Loaded model/runtime |
| `DetectionPostprocessor` | Confidence filtering, class-aware NMS, candidate-hypothesis retention, box restoration, normalization, ordering, and max-detection enforcement. | No |
| `ModelManager` | Loads/validates model checkpoint and metadata; exposes the active model; switches models only at a safe inference boundary. | Active model and metadata |
| `TaxonomyMetadata` | Ordered integer class-ID mapping and taxonomy fingerprint/version. | Immutable per model version |
| `InferenceConfig` | Runtime thresholds and detection limits; updates are atomic for subsequent frames. | Current config snapshot |
| `GpuScheduler` | Grants exclusive GPU ownership to inference or training and coordinates transitions. | Ownership state |
| `InferenceSupervisor` | Applies persistent error threshold and failure/success counter policy; stops inference on threshold. | Error counter and stop state |
| `CandidateSampleQueue` | Holds candidate frames/regions and user-reported corrections for later training review. | Queue; no model training |

The first implementation may keep `InputValidator`, `FramePreprocessor`, `DetectionPostprocessor`, `ModelManager`, and `InferenceSupervisor` as focused collaborators in a small number of modules. Do not create a plugin framework or generic pipeline framework for one detector backend.

## 4. Public contract and data flow

### 4.1 Public API

Conceptual API (names/signatures are illustrative and should be reconciled with the project's public API conventions before implementation):

```python
class GameObjectPolicy:
    def processFrame(self, frame: torch.Tensor, frameIndex: int) -> DetectionResult: ...
    def processBatch(
        self, frames: torch.Tensor, frameIndices: Sequence[int]
    ) -> tuple[DetectionResult, ...]: ...
```

The normal live path calls `processFrame`. `processBatch` is an explicit throughput path and must not add batching delay to live inference. Each result retains the original input dimensions and source frame index. A batch returns results in input order.

No `screenId`, `sessionId`, `trackId`, `resetSession`, `getRecords`, or object-history API belongs in this policy contract. If a caller needs a frame sequence number, it supplies `frameIndex`; it is metadata, not persistent identity.

### 4.2 Result model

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

Coordinates are normalized XYXY in the original frame coordinate space. A valid frame with no detections returns an empty tuple. Each localized object has one box and one or more ranked class hypotheses; hypotheses are not duplicated as separate boxes. Detection ordering follows the highest-confidence hypothesis.

Class names are resolved using the metadata associated with the active model version, not copied into every detection.

## 5. Inference sequence

1. Snapshot the active inference configuration and model/metadata references for this frame.
2. Validate the public tensor contract. Caller input errors are returned/reported as input errors and do not count as runtime failures.
3. Convert CHW to a one-item BCHW batch when needed; preserve BCHW ordering.
4. Move the tensor to the selected execution device if required.
5. Resize and letterbox to the configured target dimensions, preserving aspect ratio; retain exact per-frame transform data.
6. Convert to model-compatible precision (initially CUDA FP16 when supported, CPU FP32).
7. Invoke the detector adapter and obtain candidate predictions.
8. Apply confidence filtering and class-aware NMS while retaining the agreed alternative-class hypotheses. The candidate-retention algorithm must be selected and tested before implementation is considered complete.
9. Restore boxes from model-input coordinates to original-frame coordinates, clip valid bounds, then normalize XYXY coordinates to `[0, 1]`.
10. Sort hypotheses and detections by descending confidence, apply the configured maximum, and construct one result per frame.
11. Mark the frame successful for the inference error counter.

An operational failure in steps 4–10 is reported and increments the runtime error counter. A successful frame decrements the counter by one, minimum zero. At the configured threshold, the supervisor stops the inference routine and reports the stop reason.

## 6. Model and taxonomy lifecycle

A checkpoint is loaded together with its metadata as one versioned unit. Metadata includes at least:

- model architecture/runtime identifier and checkpoint version;
- taxonomy version/fingerprint and class count;
- ordered integer class-ID-to-name/description mapping;
- model input dimensions and preprocessing specification;
- precision/runtime compatibility information where relevant.

The `ModelManager` validates the checkpoint/metadata pair before exposing it to inference. The active model and its taxonomy metadata are treated as an immutable pair during a frame and during an active inference session. A newly trained/best checkpoint is selected and loaded only at a safe transition between inference sessions/phases, never halfway through a stream.

Taxonomy changes are handled by training/model migration, not by changing the output interpretation underneath a loaded model. Preserve compatible backbone and head parameters where possible; adapt the class-dependent head and fine-tune for additions, removals, reordering, or appearance updates. The exact migration algorithm belongs to the training design, not the inference policy.

## 7. GPU ownership and ML worker lifecycle

```text
             +------+
             | IDLE |
             +--+---+
                |
       request inference / training
          /                 \
         v                   v
   +-----------+       +-----------+
   | INFERENCE |       |  TRAINING |
   +-----+-----+       +-----+-----+
         |                   |
    stop / finish        finish / stop
         |                   |
         +---------+---------+
                   v
                 IDLE
```

Only one state owns the GPU at a time. The scheduler coordinates ownership, waits for the active operation to reach a safe stop, and grants the next owner. It does not schedule CUDA kernels or attempt concurrent training/inference priorities.

Candidate samples can be collected while inference owns the GPU, but collection/queueing must not launch training. Training begins only after inference releases GPU ownership. The first implementation should use a bounded queue and define an explicit overflow policy before enabling automatic collection; queue capacity and persistence are implementation decisions still to be made.

## 8. Configuration boundaries

Keep distinct configuration concerns separate:

- **Model configuration/metadata:** architecture, checkpoint, input dimensions, taxonomy, preprocessing compatibility. Changes generally require model initialization or a new model version.
- **Runtime inference configuration:** confidence threshold, IoU threshold, and maximum detections. Updates apply to subsequent frames without reloading weights.
- **Runtime device selection:** detect CUDA availability at initialization and select CUDA when usable, otherwise CPU. Expose the selected device read-only.
- **Supervisor configuration:** persistent maximum tolerated operational error count and its default.
- **Scheduler state:** runtime ownership state, not a user-tuned inference threshold.

A frame uses one consistent snapshot of runtime thresholds and model references. Config updates are atomic at frame boundaries.

## 9. Proposed module mapping

The mapping below is a target, not a command to create every file immediately. Preserve the repository's double-underscore source filenames and camelCase method/field style.

| Proposed source module | Responsibility | Existing module action |
|---|---|---|
| `__gameObjectPolicy.py` | Public facade | Refactor; remove session/record API |
| `__gameObjectPolicyCore.py` | Inference orchestration | Refactor; remove classifier/persistence flow |
| `__objectDetection.py` | `ObjectDetection` and box representation | Replace track-based detection model |
| `__objectResult.py` | `DetectionResult` | Replace persistent `ObjectResult` |
| `__classPrediction.py` | Ranked class hypothesis | New |
| `__objectTaxonomy.py` | Ordered integer-ID metadata view | Refactor string category tree |
| `__inferenceConfig.py` | Runtime thresholds and limits | New |
| `__framePreprocessor.py` | Tensor validation/preprocessing and transform data | New |
| `__detectionPostprocessor.py` | NMS, hypothesis retention, coordinate mapping | New |
| `adapters/detector/__yolodetector.py` | YOLO inference adapter | Refactor `track()` to detection-only inference |
| `adapters/detector/__yolodetectorconfig.py` | YOLO adapter settings | Refactor for model input `(height, width)`, device, precision, and model path |

The GPU scheduler, model manager, training runtime, and inference supervisor may belong in adjacent `fluxCore` ML/runtime packages rather than inside the policy package. Their final placement must be checked against existing package boundaries before implementation. Do not bury GPU scheduling or training orchestration inside `GameObjectPolicyCore`.

## 10. Existing implementation migration

The following existing concepts conflict with the agreed detector policy and should not be carried forward into the new public contract:

| Existing source | Current behavior | Design disposition |
|---|---|---|
| `__objectDetection.py` | Requires `trackId`; pixel-coordinate box; one confidence | Replace with frame-local box and prediction hypotheses |
| `__objectClassification.py` | Separate classifier result keyed by track ID | Remove from inference path; detector supplies class hypotheses |
| `iObjectClassifier` / `iObjectClassification` | Separate classifier protocol | Retire from this policy unless another concrete consumer is identified |
| `iObjectDetector.detectAndTrack` | Requires screen/session IDs and tracking semantics | Replace with detection-only tensor inference contract |
| `YoloObjectDetector` | Calls Ultralytics `track()` and synthesizes track IDs | Use detection inference; no tracker configuration or IDs |
| `ObjectPersistence` / `ObjectRecord` | Stores cross-frame object records and visibility | Remove from this policy; no record persistence |
| `ObjectResult` | Persistent identity, first/last-seen frame, visibility | Replace with `DetectionResult` |
| `GameObjectPolicy` | Tracks frame counters per screen/session | Keep only the supplied frame index and frame-local call behavior |
| `ObjectTaxonomy` / `ObjectCategory` | String IDs and parent category tree | Replace output mapping with ordered integer class IDs and model metadata |

Do not delete these modules blindly if another package imports them. Search all repository references and update consumers/tests as part of the migration. The inventory and source references must be refreshed after implementation.

## 11. Test design

Replace tests that assert tracking/session/persistence behavior with tests for the new contract:

1. Input validation: CHW/BCHW, RGB channel count, float32, `[0,1]`, positive variable dimensions, CPU/CUDA selection and invalid device cases.
2. Preprocessing: aspect-ratio preservation, letterbox offsets, 640×384 target compatibility, per-frame transform bookkeeping, FP16/FP32 selection.
3. Result contract: normalized original-frame XYXY, bounds, empty detections, per-frame indices, batch order, immutable result structures.
4. Multi-hypothesis: multiple class predictions per box, confidence ordering, class-aware NMS, same-class suppression, no duplicate boxes for alternate hypotheses.
5. Runtime config: threshold changes affect next frame; in-flight frame uses a stable snapshot; max detection cap.
6. Model lifecycle: metadata/checkpoint compatibility, taxonomy mapping, failed load leaves active model intact, model switch only at safe boundary.
7. Error supervisor: input errors excluded, operational failures increment, successes decrement, threshold stops inference and reports reason.
8. Scheduler: exclusive GPU ownership, queued training waits for inference stop, inference waits for training stop, safe release on exceptions.
9. Performance: measure full single-frame latency and batch throughput on the target RTX 4060; report preprocessing, model, postprocessing, and end-to-end timings separately.

The existing smoke tests for track IDs, session scope, frame lifecycle, and persistence describe the old behavior and must be replaced rather than treated as acceptance tests for the new design.

## 12. Decisions still required before implementation

1. Confirm the exact detector/model runtime and checkpoint source (YOLO26n remains the discussed baseline candidate; current adapter test fixture uses a YOLOv8 name and is not authoritative).
2. Confirm the chosen YOLO runtime can accept the public tensor contract and a non-square 640×384 target without silently changing dimensions.
3. Select the exact multi-label candidate-retention and class-aware NMS implementation. The public contract is decided; the algorithm is not.
4. Define the `frameIndex` source/ownership convention for callers and batch API.
5. Decide whether batch results should be a tuple/list and whether frame indices are mandatory for batch calls.
6. Define bounded candidate queue capacity, overflow behavior, and whether queued samples are memory-only or persisted.
7. Locate shared model manager, GPU scheduler, and training runtime in the existing package architecture.
8. Define persistent config storage location/schema using the project's existing configuration utilities.

These decisions should be resolved in focused design follow-ups or explicitly marked deferred; they must not be silently guessed during implementation.
