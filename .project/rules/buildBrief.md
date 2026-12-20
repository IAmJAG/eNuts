# KGRecorder — Configurable Recording Storage and Session Management

## Objective

Implement reliable, configurable recording storage and session management for KGRecorder.

Recording output must be saved to a user-configurable root. Session metadata and artifacts must remain consistent, and users must be able to organize and manage sessions safely.

Existing implementation details and suspected defects must be rechecked against the current source before changes are made.

## Prerequisites

**Before implementation, read and satisfy every requirement in `.project/rules/BRIEF_PREREQUISITES.md`.**

Also read:
- `.project/inventory.md`
- `.project/buildKnowledge.md`
- `.project/rules/namingConventions.md`
- `.project/rules/codingStyle.md`
- `.project/rules/documentation.md`

Do not begin implementation until the mandatory prerequisites and task-specific architecture review are complete.

# Build Instructions

## 1. Functional Requirements

### 1.1 Storage and Session Identity

- Use a configurable recording root directory.
- Each session receives a full UUID that remains stable for the lifetime of that session, including rename operations.
- Store each session in a dedicated directory beneath its category.
- Use a readable directory/display name in the form `<category>_<last-four-UUID-characters>`, subject to safe-name and collision validation.
- Each session directory contains:
  - `recording.mp4`
  - `events.jsonl`
  - `meta.json`
- A new recording always creates a new session.
- Do not implement pause/resume or append-to-existing-session behavior unless separately approved.
- The filesystem is the source of truth unless investigation demonstrates a compelling reason for another persistence mechanism.

### 1.2 Metadata

`meta.json` should capture, as applicable:

- stable session UUID;
- category;
- display name;
- device identity;
- creation/start/end timestamps;
- recording status;
- expected artifact names and artifact validation state;
- frame/event counts and relevant diagnostics;
- pinned state.

Use a versioned or otherwise forward-compatible schema if required by existing project patterns.

Validate metadata before trusting it during session discovery.

### 1.3 Recording Lifecycle and Integrity

- A START request must not be acknowledged as successful until the session and writer have initialized successfully.
- A STOP request must not be acknowledged as successful until the writer has completed, metadata has been written, and required artifacts have been validated.
- Validate that the MP4 is actually decodable, not merely present or non-empty.
- Validate JSONL structure and metadata consistency.
- Define and test the zero-frame outcome explicitly.
- Do not silently treat an empty or invalid video as a successful recording.
- Writer failures must be surfaced to the owning service and reflected in session status/diagnostics.
- Prevent overlapping writers or unsafe cleanup while a writer is still active or finalizing.

### 1.4 KGRecorder Page

The right panel should contain:

- device selection;
- recording state;
- category selection;
- Current Sessions filtered by the selected category.

Each session row should provide:

- session display name;
- a small edit/pencil icon;
- a small pin icon;
- a small delete icon.

**Do not display textual `Pinned` or `Unpinned` labels. The pin icon alone communicates the state.**

Sort sessions with pinned sessions first, then newest-created first within each group.

Pin state must persist across application restart.

Pinning must not change the session UUID, display name, or creation timestamp.

### 1.5 Rename

- The edit icon activates inline name editing.
- Enter commits.
- Escape cancels.
- Focus loss commits if consistent with the existing UI convention.
- Reject empty, unsafe, invalid, or duplicate names.
- Rename the session directory and update metadata safely.
- Preserve the stable UUID.
- Do not allow rename while the session is active, stopping, or finalizing.
- Handle filesystem errors without leaving metadata and directory names inconsistent.

### 1.6 Delete

- Require confirmation before deletion.
- Do not allow deletion of an active, stopping, or finalizing session.
- If deletion fails, retain the session in the UI and report the failure.
- Avoid partial deletion that makes a recoverable session undiscoverable.
- Define safe behavior for partial filesystem failures.

### 1.7 Session Manager in Settings

Provide a full Session Manager under Settings with:

- configurable recording root path;
- validation and persistence of the root path;
- category creation, rename, and deletion;
- session listing and management;
- metadata and artifact inspection;
- clear identification of incomplete or failed sessions.

Do not add a Session Manager button to the KGRecorder BottomBar.

### 1.8 BottomBar

Keep Start/Stop controls left-aligned and at their natural/fixed size.

Do not let the addition of session management controls distort the existing command bar layout.

## 2. Architecture Constraints

- Establish one authoritative owner for recording storage and session filesystem operations.
- Keep recording lifecycle/writer responsibilities in the appropriate recording service.
- Keep UI code responsible for user interaction and presentation, not direct low-level filesystem lifecycle management.
- Explicitly pass the configured destination across process boundaries.
- Do not assume separate UI and Tensor processes resolve `Path.home()` to the same location or share equivalent configuration.
- Preserve existing message contracts where possible.
- Document and test any contract changes.
- Avoid introducing a registry database unless source investigation proves the filesystem representation is insufficient.

## 3. Investigation Starting Points

Use `.docs/rules/inventory.md` first to confirm current paths and ownership.

Previously identified likely starting points include:

- `src/eNuts/services/recorder/__kgRecorderService.py`
- `src/eNuts/services/relays/tensorService/__tensorClient.py`
- `src/eNuts/services/serviceMessasges/streamer/__recordingControl.py`
- `src/eNuts/UI/pages/__kgRecorder.py`
- `src/eNuts/UI/navigation/__sideBarMenuBuilder.py`
- `src/eNuts/UI/navigation/__navigation.py`
- `src/eNuts/UI/navigation/__pageKeys.py`
- `src/jAGQt/widgets/page/__page.py`
- `src/jAGQt/widgets/commandBar/__commandBar.py`
- `src/jAGQt/widgets/commandBar/__commandBarGroup.py`
- `.test/kg_recorder/test_kg_recorder.py`

These are investigation leads, not a substitute for tracing actual callers and dependencies.

Confirm current names and locations before relying on them.

## 4. Implementation Phases and Independent Verification

Each phase must be independently testable and must meet the global phase requirements in `.docs/rules/BRIEF_PREREQUISITES.md`.

### Phase 1 — Storage Model and Destination Configuration

Implement:

- storage root configuration;
- category/session path model;
- stable UUID identity;
- safe path/name validation;
- explicit destination handoff design.

Tests:

- valid and invalid roots;
- unavailable/unwritable roots;
- path traversal and unsafe names;
- duplicate names and suffix collisions;
- stable UUID generation and path derivation;
- configured destination propagation across process boundaries.

### Phase 2 — Session Manager Service

Implement:

- session discovery;
- session CRUD operations;
- category operations;
- metadata handling;
- pin persistence;
- sorting;
- safe failure behavior.

Tests:

- create/list/rename/pin/unpin/delete;
- persistence after service reconstruction;
- duplicate/invalid rename;
- category deletion policy;
- active-session protection;
- malformed or missing metadata;
- filesystem failures and partial-operation recovery;
- pinned-first/newest-first ordering.

### Phase 3 — Recording Lifecycle and Artifact Validation

Integrate session creation with recording START/STOP/abort lifecycle and validate generated artifacts.

Tests:

- writer initialization, frame write, event write, finalization;
- synthetic frames and events without Android hardware;
- MP4 decode validation using the project's available video stack;
- JSONL parse and metadata consistency;
- zero-frame behavior;
- writer initialization/write/finalization failures;
- STOP acknowledgment only after finalization and validation;
- abort/finalize races and protection against overlapping writers.

### Phase 4 — KGRecorder Right-Panel UI

Implement:

- category filtering;
- current session rows;
- inline rename;
- pin;
- delete confirmation;
- status presentation.

Tests:

- programmatic Qt tests for rendering and signal/handler behavior;
- category filtering and sorting;
- inline edit commit/cancel;
- pin icon state without textual Pinned/Unpinned labels;
- active-session restrictions;
- deletion failure presentation.

### Phase 5 — BottomBar Layout

Adjust the command bar so Start/Stop remain left-aligned and natural/fixed size, with no Session Manager button.

Tests:

- programmatic layout assertions where feasible;
- regression tests for existing command bar actions and sizing.

### Phase 6 — Settings Session Manager

Add the Settings page/navigation integration and full management workflow.

Tests:

- navigation registration and page reachability;
- root path validation and persistence;
- category/session management;
- metadata/artifact inspection;
- incomplete/failed session identification;
- navigation regression tests.

### Phase 7 — Integration and Regression

Run the full relevant test suite and verify end-to-end behavior across UI, services, storage, and process boundaries.

Tests:

- create, record, stop, validate, restart, discover, pin, rename, and delete;
- configured root used consistently by all participating processes;
- failure recovery and incomplete-session visibility;
- existing KGRecorder, navigation, and command bar regression suites.

## 5. Cross-Phase Safety Requirements

- Never acknowledge successful START before successful initialization.
- Never acknowledge successful STOP before finalization and validation.
- Never rename or delete a session while it is active or finalizing.
- Preserve recoverability when filesystem operations fail.
- Keep session UUID stable across rename.
- Persist pin state without mutating creation time.
- Do not silently discard writer errors.
- Keep UI and Tensor-side destination configuration consistent through explicit configuration/message handoff.
- Ensure asynchronous writer shutdown and queue draining are bounded and observable.

## 6. Known Areas Requiring Source Verification

The following were previously identified as possible defects or weak test areas.

They are investigation prompts, not assertions that the current code still contains these defects.

- queue drop-oldest behavior and dropped-frame accounting;
- task completion accounting for discarded queue entries;
- counters incremented before successful enqueue or counted more than once;
- STOP boundary behavior for delayed pre-STOP events;
- START acknowledgment behavior when writer initialization fails;
- abort behavior while writer finalization is in progress;
- queue-drain code swallowing writer exceptions;
- MP4 close/finalization suppressing mux errors;
- weak artifact validation, especially zero-frame handling;
- unbounded event buffering;
- PTS adjustment not being observable;
- distinction between ingress and capture timestamps;
- Qt modifier-key event dispatch and modifier conversion;
- mouse release outside the image leaving pressed state set;
- key-release focus eligibility;
- test fixtures using bytes where ndarray shape is expected;
- stale JPEG tests;
- event round-trip tests swallowing decode exceptions;
- UI tests that do not dispatch handlers;
- timestamp tests that test monotonic clock calls without exercising application behavior;
- MP4 integration tests that do not adequately validate the produced file;
- absence of live Android IPC coverage.

Verify each item against current source and tests before deciding whether it is relevant.

Record confirmed findings in `.docs/rules/FAILURES_AND_BLOCKS.md` with evidence and `Action: Pending Discussion`.

## 7. Documentation Deliverables

During implementation:

- update `.docs/rules/inventory.md` when structure or ownership changes;
- update `.docs/rules/BUILD_KNOWLEDGE.md` with verified architecture, library, lifecycle, and testing knowledge;
- maintain `.docs/rules/FAILURES_AND_BLOCKS.md`;
- keep all references consistent with `.docs/rules/`.

## 8. Completion Criteria

The work is complete only when:

- all phases meet their acceptance criteria;
- relevant automated tests have been run and results reported accurately;
- recording output is stored at the configured destination across process boundaries;
- session metadata and artifacts are consistent and validated;
- rename, pin, delete, category management, and restart persistence work safely;
- Settings Session Manager and KGRecorder UI integration are verified;
- BottomBar layout requirements are met;
- unresolved failures and verification gaps are recorded in `.docs/rules/FAILURES_AND_BLOCKS.md`;
- `.docs/rules/inventory.md` and `.docs/rules/BUILD_KNOWLEDGE.md` reflect verified changes;
- final reporting distinguishes completed work, failed tests, unrun tests, and remaining risks.