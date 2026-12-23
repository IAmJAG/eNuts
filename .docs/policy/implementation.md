# eNuts Game Object Detection — Implementation Plan

**Status:** Proposed implementation baseline  
**Target:** Working, testable game-object detection policy  
**Approach:** Vertical-slice implementation, followed by incremental validation  
**Primary principle:** No phase passes based on code completion alone. Acceptance must be demonstrated by test results.

---

## 1. Execution rules

1. Implement the smallest working version first.
2. Every task must produce executable tests or measurable evidence.
3. Do not implement future training, evolution, tracking, or application features.
4. Reuse YOLO26 capabilities wherever practical. Do not duplicate its preprocessing, decoding, or NMS without a demonstrated need.
5. Keep the eNuts public result contract independent of YOLO26's internal output format.
6. Use deterministic fake-model tests for behavior that should not depend on GPU availability.
7. Use real-model tests for integration and actual inference behavior.
8. Record test results in machine-readable JUnit XML.
9. A failed acceptance criterion blocks progression to the next dependent phase.
10. Do not reopen agreed requirements without implementation evidence.

### Test evidence convention

Every completed task should produce:

- Test file(s).
- Test execution result.
- JUnit XML report.
- Relevant failure details, if any.
- Benchmark output where applicable.

Suggested test invocation:

    pytest <test-path> -v --junitxml=<report-path>

Suggested report organization:

    .test/
      policy/
        gameObject/
          unit/
          integration/
          acceptance/
          performance/
          fixtures/
      reports/
        gameObject/

The exact directory and naming conventions should be checked against the repository before creating the files.

---

# PHASE 0 — Implementation Readiness

**Objective:** Establish a reproducible development and test environment.

## Task 0.1 — Verify the execution environment

Tests:
- Verify Python version.
- Verify PyTorch import.
- Verify YOLO26 dependency import.
- Verify CUDA availability.
- Verify GPU device initialization when available.

Acceptance criteria:
- [ ] Environment checks execute without unexpected exceptions.
- [ ] PyTorch reports the expected installation.
- [ ] CUDA availability is reported accurately.
- [ ] The selected YOLO26 implementation can be imported.
- [ ] Environment information is captured in test output.

Evidence:
- Environment validation test report.

## Task 0.2 — Verify the detector integration point

Tests:
- Load the selected YOLO26 implementation.
- Instantiate or load a model using a known test configuration.
- Run a minimal inference.
- Inspect the returned structure.

Acceptance criteria:
- [ ] Model initialization succeeds.
- [ ] One inference completes.
- [ ] Output tensors or detection objects are accessible.
- [ ] Model output dimensions and coordinate conventions are documented.
- [ ] No custom detector implementation is required to prove this path.

Evidence:
- YOLO26 smoke-test report.
- Captured model output schema.

**PHASE GATE:** The selected detector must be executable before policy implementation begins.

---

# PHASE 1 — Minimal Working Inference

**Objective:** Prove that one input tensor can produce valid detections.

This is the first working vertical slice.

## Task 1.1 — Load a known model

Tests:
- Load the selected model.
- Verify model initialization.
- Verify model metadata is accessible.
- Verify model execution device.

Acceptance criteria:
- [ ] Model loads successfully.
- [ ] Model metadata is accessible.
- [ ] Model class count can be determined.
- [ ] Model can execute on the selected device.

## Task 1.2 — Execute one frame

Tests:
- Supply a valid RGB CHW tensor.
- Execute inference.
- Verify that the model returns a valid detection output.
- Test an image containing no detectable objects.

Acceptance criteria:
- [ ] Valid input completes inference.
- [ ] Output is structurally valid.
- [ ] Empty detections are handled without an exception.
- [ ] No application or video-stream dependency is required.

## Task 1.3 — Verify coordinate restoration

Tests:
- Use images with known dimensions.
- Test different aspect ratios.
- Test letterbox padding.
- Verify returned coordinates against known expected locations.

Acceptance criteria:
- [ ] Coordinates refer to the original image, not the resized model input.
- [ ] XYXY ordering is correct.
- [ ] Coordinates remain within original image bounds.
- [ ] Letterbox padding does not introduce coordinate displacement.
- [ ] Coordinate restoration passes defined numerical tolerances.

## Task 1.4 — Measure initial inference performance

Tests:
- Warm up the model.
- Run repeated single-frame inference.
- Measure preprocessing, model execution, and total latency.
- Record device and input dimensions.

Acceptance criteria:
- [ ] Benchmark executes reproducibly.
- [ ] Warm-up iterations are excluded from steady-state measurements.
- [ ] Median and p95 latency are reported.
- [ ] Peak GPU memory is reported when available.
- [ ] Results are recorded as the initial performance baseline.

**PHASE GATE:** One frame can be processed end-to-end, and its detection coordinates can be independently verified.

Deliverable:
- Minimal executable YOLO26 inference experiment.
- Baseline benchmark report.

---

# PHASE 2 — Public Policy Contract

**Objective:** Introduce the eNuts policy boundary and output structures.

## Task 2.1 — Implement result structures

Structures:
- ClassPrediction
- BoundingBox
- ObjectDetection
- DetectionResult

Tests:
- Construction.
- Type validation where applicable.
- Immutability.
- Collection ordering.
- Empty detection collection.

Acceptance criteria:
- [ ] Result structures match the agreed conceptual contract.
- [ ] Bounding boxes use normalized XYXY coordinates.
- [ ] Predictions support multiple class hypotheses.
- [ ] Alternative predictions are not represented as duplicate boxes.
- [ ] Result objects are immutable.
- [ ] Empty results are valid.

## Task 2.2 — Implement the policy adapter

Tests:
- Instantiate GameObjectPolicy.
- Supply one valid tensor.
- Verify the returned result structure.
- Verify that YOLO26-specific output structures do not escape the adapter.

Acceptance criteria:
- [ ] Policy accepts the agreed tensor contract.
- [ ] Policy returns eNuts result structures.
- [ ] Detector internals remain hidden from consumers.
- [ ] No application, transport, tracking, or training dependency is introduced.

## Task 2.3 — Implement input validation

Tests:
- CHW tensor.
- BCHW tensor.
- Invalid rank.
- Invalid channel count.
- Invalid dtype.
- Out-of-range values.
- Zero-sized spatial dimensions.
- Unsupported device.

Acceptance criteria:
- [ ] Valid input is accepted.
- [ ] Invalid input is rejected deterministically.
- [ ] Input errors are distinguishable from operational inference failures.
- [ ] Invalid input does not increment the operational failure counter.

**PHASE GATE:** The policy can accept a tensor and return the public result contract without exposing YOLO26 internals.

---

# PHASE 3 — Detection Semantics and Configuration

**Objective:** Implement the agreed detection behavior and runtime settings.

## Task 3.1 — Implement preprocessing

Tests:
- RGB input.
- Variable image dimensions.
- Aspect-ratio preservation.
- Letterbox dimensions.
- Padding and coordinate transformation.
- CPU and CUDA execution.

Acceptance criteria:
- [ ] Input dimensions are validated.
- [ ] Preprocessing preserves aspect ratio.
- [ ] Initial model input target is 640 × 384 (W × H).
- [ ] Preprocessing supports different original frame dimensions.
- [ ] Coordinate restoration is consistent with preprocessing.

## Task 3.2 — Implement candidate confidence filtering

Tests:
- Predictions below threshold.
- Predictions equal to threshold.
- Predictions above threshold.
- Multiple class predictions.
- No qualifying predictions.

Acceptance criteria:
- [ ] Candidate confidence threshold applies to individual class predictions.
- [ ] Predictions below threshold are removed.
- [ ] Qualifying predictions are sorted descending.
- [ ] Candidates with no retained predictions are discarded.

## Task 3.3 — Implement prediction retention

Tests:
- ALL mode.
- TOP_K mode.
- K = 1.
- K greater than available predictions.
- Invalid K.
- Threshold filtering before retention.

Acceptance criteria:
- [ ] ALL retains every qualifying prediction.
- [ ] TOP_K retains no more than K qualifying predictions.
- [ ] K must be positive when TOP_K is selected.
- [ ] Retention happens after confidence filtering.
- [ ] Prediction order remains descending by confidence.

## Task 3.4 — Implement class-aware NMS

Tests:
- Overlapping boxes of the same class.
- Overlapping boxes of different classes.
- Boxes below and above the IoU threshold.
- Multiple class hypotheses.
- Empty candidates.

Acceptance criteria:
- [ ] Same-class overlapping detections are suppressed according to the configured IoU threshold.
- [ ] Different classes do not suppress each other solely because of overlap.
- [ ] NMS uses qualifying prediction confidence scores.
- [ ] Resulting detection records have valid prediction collections.

## Task 3.5 — Implement maximum detections

Tests:
- No detections.
- Fewer detections than maximum.
- More detections than maximum.
- Different confidence scores.

Acceptance criteria:
- [ ] Maximum detections caps detection records per frame.
- [ ] It does not cap the number of predictions within a detection.
- [ ] Retained detection records are ordered by leading prediction confidence.

## Task 3.6 — Implement runtime configuration

Settings:
- Candidate confidence threshold.
- IoU threshold.
- Maximum detections.
- Prediction retention mode.
- Prediction retention K.

Tests:
- Valid configuration.
- Invalid configuration.
- Change settings between inference calls.
- Verify settings after a change.

Acceptance criteria:
- [ ] Configuration values are validated.
- [ ] Changes affect subsequent inference.
- [ ] Changes do not require model reload.
- [ ] Changes do not require retraining.
- [ ] Existing result structures remain unchanged.

**PHASE GATE:** All agreed detection semantics pass deterministic tests.

---

# PHASE 4 — Operational Reliability

**Objective:** Implement the agreed warning, recovery, and halt behavior.

## Task 4.1 — Implement operational failure tracking

Tests:
- One inference failure.
- Multiple consecutive failures.
- Successful inference after failure.
- Repeated recovery.
- Counter lower bound.

Acceptance criteria:
- [ ] Operational failures increment the counter.
- [ ] Successful inference decrements the counter by one.
- [ ] Counter never falls below zero.
- [ ] Invalid caller input is excluded from the counter.

## Task 4.2 — Implement warning reporting

Tests:
- Force an inference exception.
- Capture warning invocation.
- Inspect the supplied exception object.

Acceptance criteria:
- [ ] Every operational inference failure emits an immediate warning.
- [ ] Warning uses the global warning function.
- [ ] Original exception is passed through err=exception.
- [ ] Warning is emitted even for the failure that reaches the threshold.

## Task 4.3 — Implement threshold halt

Tests:
- Fail below threshold.
- Fail exactly at threshold.
- Verify exception chaining.
- Invoke inference after halt.

Acceptance criteria:
- [ ] Processing continues below the configured threshold.
- [ ] Reaching the threshold halts inference.
- [ ] Threshold exception preserves the triggering exception as its cause.
- [ ] Subsequent calls fail immediately.
- [ ] The detector is not invoked again after halt.

## Task 4.4 — Persist the operational threshold

Tests:
- Load configuration.
- Save configuration.
- Reload configuration.
- Test invalid threshold values.

Acceptance criteria:
- [ ] Threshold is persistently configurable.
- [ ] Reloading configuration preserves the value.
- [ ] Invalid values are rejected.
- [ ] Default behavior is deterministic.

**PHASE GATE:** All operational failure and recovery scenarios pass automated tests.

---

# PHASE 5 — Batch Inference and Performance

**Objective:** Support batches without compromising the low-latency single-frame path.

## Task 5.1 — Implement BCHW processing

Tests:
- Batch size one.
- Batch size greater than one.
- Different frame dimensions where supported by the preprocessing strategy.
- Ordered results.
- Empty detections within a batch.

Acceptance criteria:
- [ ] BCHW input is accepted.
- [ ] One result is returned per input frame.
- [ ] Results preserve input order.
- [ ] Each result has the correct original frame dimensions.
- [ ] Each result has the corresponding caller-supplied frame index.

## Task 5.2 — Verify CHW and BCHW consistency

Tests:
- Process the same frames individually.
- Process the same frames as a batch.
- Compare detection results.

Acceptance criteria:
- [ ] Single-frame and batch paths produce equivalent detection semantics.
- [ ] Minor numerical differences are within documented tolerance.
- [ ] Batch processing does not reorder frames.

## Task 5.3 — Benchmark batch performance

Tests:
- Batch sizes 1, 2, 4, 8, and larger sizes where memory permits.
- Measure latency and throughput.
- Record peak memory.
- Compare against single-frame baseline.

Acceptance criteria:
- [ ] Benchmark results are reproducible.
- [ ] Throughput and latency are reported separately.
- [ ] Memory consumption is reported.
- [ ] No performance regression is accepted without documented justification.

## Task 5.4 — Select the default execution path

Acceptance criteria:
- [ ] Single-frame processing remains the low-latency default.
- [ ] Batch processing is available when throughput is preferred.
- [ ] No artificial waiting for batch accumulation is introduced.
- [ ] The chosen behavior is documented with benchmark evidence.

**PHASE GATE:** Single-frame and batch inference both pass correctness tests, and performance trade-offs are measured.

---

# PHASE 6 — Real-Data Validation

**Objective:** Verify the detector against representative game screenshots.

## Task 6.1 — Establish a small validation dataset

Requirements:
- Representative screenshots.
- Known object locations.
- Class annotations.
- Images containing no target objects.
- Images with overlapping objects.
- Images with visually similar classes.

Acceptance criteria:
- [ ] Dataset manifest is reproducible.
- [ ] Annotation format is documented.
- [ ] Every test image has a stable identifier.
- [ ] Dataset is separated from training data where applicable.

## Task 6.2 — Evaluate detection quality

Metrics:
- Precision.
- Recall.
- F1 score.
- Intersection over Union.
- Per-class results.

Acceptance criteria:
- [ ] Evaluation script executes automatically.
- [ ] Metrics are generated from the validation dataset.
- [ ] Results are reported per class and overall.
- [ ] The evaluation output is machine-readable.
- [ ] Any quality target is explicitly approved before being treated as a release gate.

## Task 6.3 — Evaluate coordinate correctness

Tests:
- Compare predicted boxes against annotations.
- Check normalized coordinates.
- Check boundary clipping.
- Check different image aspect ratios.

Acceptance criteria:
- [ ] Coordinate errors are within the approved tolerance.
- [ ] No invalid or inverted boxes are returned.
- [ ] Boxes remain within normalized bounds.

## Task 6.4 — Evaluate taxonomy metadata

Tests:
- Load model metadata.
- Resolve class IDs.
- Validate class count.
- Validate ordered class mapping.

Acceptance criteria:
- [ ] Every returned class ID resolves against the producing model's metadata.
- [ ] No class name is inferred from an unrelated taxonomy.
- [ ] Metadata and model class count agree.

**PHASE GATE:** The detector produces measurable, reproducible results on representative game screenshots.

---

# PHASE 7 — Integration and Release Readiness

**Objective:** Confirm that the policy can be used as an independent component.

## Task 7.1 — Verify policy isolation

Tests:
- Import policy independently.
- Instantiate without application services.
- Run inference using a supplied tensor.
- Inspect dependencies.

Acceptance criteria:
- [ ] Policy does not require application or UI initialization.
- [ ] Policy does not own video transport.
- [ ] Policy does not implement tracking.
- [ ] Policy does not perform OCR.
- [ ] Policy does not own training or model evolution.

## Task 7.2 — Verify configuration integration

Tests:
- Load eNuts configuration.
- Read game-object policy settings.
- Resolve configured model paths.
- Verify runtime settings.

Acceptance criteria:
- [ ] Configuration uses the agreed eNutsConfiguration hierarchy.
- [ ] Model storage paths are resolved correctly.
- [ ] Runtime settings are available to the policy.
- [ ] Missing or invalid configuration is handled deterministically.

## Task 7.3 — Execute the complete automated test suite

Acceptance criteria:
- [ ] All required unit tests pass.
- [ ] All required integration tests pass.
- [ ] All required acceptance tests pass.
- [ ] No unexpected test failures remain.
- [ ] JUnit reports are generated.
- [ ] Test results are traceable to task IDs.

## Task 7.4 — Produce the release evidence

Required artifacts:
- Test report.
- Benchmark report.
- Validation dataset manifest.
- Detection quality report.
- Configuration example.
- Public API documentation.
- Known limitations.

Acceptance criteria:
- [ ] All release artifacts are available.
- [ ] Every mandatory acceptance criterion has supporting evidence.
- [ ] Known limitations are documented.
- [ ] No unresolved critical defects remain.

**FINAL GATE:** GameObjectPolicy is accepted as a working, independently testable inference component.

---

# 8. Deferred work — explicitly outside this delivery

These are not blockers for the detector release:

- Tracking and cross-frame identity.
- OCR and text interpretation.
- Training orchestration.
- Model evolution and selection.
- Automated taxonomy evolution.
- Training-run categorization and management.
- Advanced model lifecycle management.
- GPU scheduling.
- Application or bot decision logic.

They should be planned separately after the inference component has been validated.

---

# 9. Completion dashboard

A phase is complete only when all mandatory tasks pass.

| Phase | Deliverable | Exit condition |
|---|---|---|
| 0 | Reproducible environment | Detector executable |
| 1 | Minimal inference spike | Verified single-frame detections |
| 2 | Policy contract | Valid eNuts result structures |
| 3 | Detection semantics | All filtering and NMS tests pass |
| 4 | Operational reliability | Recovery and halt tests pass |
| 5 | Batch and performance | Correctness and benchmarks pass |
| 6 | Real-data validation | Quality metrics generated |
| 7 | Release candidate | All required evidence passes |

## 10. Release decision

A release must not be approved merely because the test suite exits successfully.

The release decision requires:

1. All mandatory functional tests passing.
2. All operational error tests passing.
3. All coordinate and output-contract tests passing.
4. Real-data validation results available.
5. Performance measurements available.
6. No unresolved critical defects.
7. Every mandatory acceptance criterion linked to test evidence.

**Important:** Detection-quality targets and performance targets must be agreed from actual baseline measurements. They must not be invented as arbitrary pass thresholds before the first working inference experiment.