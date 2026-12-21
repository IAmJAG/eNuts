# KGRecorderService — unified kw slice

## What it is
`KGRecorderService` manages multi-device recording sessions. Each `KGRecordingSession` owns a single bounded ordered queue of typed entries (frames + actions/events), a background writer worker, PyAV MP4 encoding, and atomic JSONL/meta persistence.

## What it does
- `startSession(deviceId, ownerId, width, height)` — creates a session and starts recording; returns the session.
- `stopSession(deviceId)` — stops, awaits finalization (5 s), validates artifacts (`recording.mp4`, `events.jsonl`, `meta.json`), releases the mapping.
- `abortSession(deviceId)` — aborts and waits for the writer worker to exit before releasing the mapping.
- `disconnectDevice(deviceId)` — aborts `RECORDING`/`STOPPING` sessions, preserving partial artifacts with `writerStatus` "aborted".
- `KGRecordingSession.enqueueEvent` / `enqueueFrame` — append typed entries to the single FIFO queue with overflow policy (`drop_oldest`/`drop_newest`/`block`/`error`).
- `_validateSessionArtifacts` — verifies all three artifacts exist; meta.json valid JSON with required fields; events.jsonl line count matches meta.eventCount; recording.mp4 decodable and frame count matches meta.frameCount.

## How to use it
```python
svc = KGRecorderService()
session = await svc.startSession(deviceId, ownerId, width, height)
# enqueue frames/events while recording
result = await svc.stopSession(deviceId)  # True iff COMPLETED + valid artifacts
```

## Verification
- **Status:** drifted (.src/ contradicts .docs/: src writes recording.mp4/events.jsonl/meta.json via PyAV MP4Writer + bounded queue + startSession/stopSession; docs claim video.h264/session.json driven by ON_FRAME emitter via bind/start/stop)
- **Code anchor:** file:src/eNuts/services/recorder/__kgRecorderService.py#L758 (class KGRecorderService), line 827 (startSession), line 854 (stopSession), line 886 (_validateSessionArtifacts)
- **Doc anchor:** slice:.docs/eNuts/services/recorder/kgRecorderService.md#L2 (overview: video.h264/session.json, ON_FRAME), line 13 (bind/start/stop), line 26 (C_VIDEO_NAME/C_MANIFEST_NAME)

## Contracts / Invariants
- FIFO enqueue order preserves (timestamp, sequence) ordering for frames.
- Events buffered in memory and written sorted by (eventTimestampNs, sequence) atomically (temp file + os.replace) on stop.
- MP4 frames padded to even dimensions for yuv420p; PTS strictly increasing.
- stopSession returns True only when state is COMPLETED and all artifacts validate.
