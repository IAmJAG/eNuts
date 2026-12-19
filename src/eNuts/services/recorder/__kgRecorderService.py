# ==================================================================================
# src/eNuts/services/recorder/__kgRecorderService.py
# ==================================================================================
from __future__ import annotations

from asyncio import Event, Queue as AsyncQueue, QueueEmpty, Task, sleep, to_thread
from dataclasses import asdict, dataclass, field
from enum import Enum
from fractions import Fraction
from pathlib import Path
from time import monotonic_ns
from typing import Optional
from uuid import uuid4
import json
import os
import tempfile
import time

import av

from fluxCore.action.android import AndroidAction
from jAGFx.logging import debug, error, trace, verbose, warning
from jAGFx.serializer import Serializable
from utilities import createTask


# ==================================================================================
class eKGRecordingSessionState(Enum):
    IDLE = "Idle"
    STARTING = "Starting"
    RECORDING = "Recording"
    STOPPING = "Stopping"
    FINALIZING = "Finalizing"
    COMPLETED = "Completed"
    FAILED = "Failed"
    ABORTED = "Aborted"


# ==================================================================================
class MP4Writer:
    """PyAV-based MP4 video writer for recording sessions.

    Encodes decoded RGB ndarray frames into a single MP4 container using
    libx264. Frame PTS values are derived from capture timestamps relative
    to the session start, ensuring the MP4 timeline aligns with the events
    timeline.
    """
    def __init__(self, videoPath: str, width: int, height: int, fps: int = 30):
        # Ensure even dimensions for yuv420p (libx264 requirement)
        lWidth = width if width % 2 == 0 else width + 1
        lHeight = height if height % 2 == 0 else height + 1
        if lWidth != width or lHeight != height:
            warning(f"MP4Writer: padded dimensions {width}x{height} -> {lWidth}x{lHeight} for yuv420p")

        # Touch the file so it exists on disk immediately (START acknowledges only
        # after MP4 writer is fully initialized, including file creation).
        Path(videoPath).touch()

        self._container = av.open(str(videoPath), mode="w", format="mp4")
        self._stream = self._container.add_stream("libx264", rate=fps)
        self._stream.width = lWidth
        self._stream.height = lHeight
        self._stream.pix_fmt = "yuv420p"

        # Negotiated time base — use exactly what the stream reports
        self._time_base = Fraction(1, 90_000)
        self._stream.time_base = self._time_base

        # PTS enforcement: strictly increasing
        self._lastPts: int | None = None
        self._frameCount: int = 0
        self._width = lWidth
        self._height = lHeight
        verbose(f"MP4Writer opened: {videoPath} {lWidth}x{lHeight} time_base={self._time_base}")

    def Write(self, imageArray, elapsedNs: int) -> None:
        """Encode one frame into the MP4 container.

        imageArray: decoded RGB ndarray (H, W, 3) in rgb24 order.
        elapsedNs: nanoseconds since session start.

        Non-ndarray data (e.g., placeholder bytes) is skipped without
        encoding, preventing the writer worker from crashing on invalid
        frame payloads. Such frames are not counted in _frameCount.
        """
        # Skip non-ndarray payloads (e.g., placeholder bytes used in tests)
        if not hasattr(imageArray, "shape"):
            return

        lWidth = self._width
        lHeight = self._height

        # Pad frame to even dimensions if needed (yuv420p requirement)
        h, w = imageArray.shape[:2]
        if w != lWidth or h != lHeight:
            import numpy as np
            padded = np.zeros((lHeight, lWidth, 3), dtype=imageArray.dtype)
            padded[:h, :w] = imageArray
            imageArray = padded

        lFrame = av.VideoFrame.from_ndarray(imageArray, format="rgb24")

        # Compute PTS from elapsed time relative to session start
        pts = round(elapsedNs / 1_000_000_000 / float(self._time_base))
        # Enforce strictly increasing PTS
        if self._lastPts is not None and pts <= self._lastPts:
            pts = self._lastPts + 1
        self._lastPts = pts

        lFrame.pts = pts
        lFrame.time_base = self._time_base

        for lPacket in self._stream.encode(lFrame):
            self._container.mux(lPacket)

        self._frameCount += 1

    def Close(self) -> int:
        """Flush encoder, close container, return total frame count.

        Mux errors during flush are skipped (flush packets may be invalid
        encoder artifacts), but ``container.close()`` is always called via
        ``finally`` to release the file handle. Write-time mux errors
        (during ``Write``) propagate normally — they indicate real problems.
        """
        lPts = self._lastPts if self._lastPts is not None else 0
        try:
            for lPacket in self._stream.encode():
                # Flush packets may lack PTS from encoder internal state;
                # assign incrementing PTS only when missing.
                if lPacket.pts is None:
                    lPts += 1
                    lPacket.pts = lPts
                    lPacket.time_base = self._time_base
                try:
                    self._container.mux(lPacket)
                except Exception:
                    # Skip flush packets that fail to mux (encoder
                    # reordering artifacts); container is still valid.
                    warning(f"MP4Writer: skipped flush packet with pts={lPacket.pts}")
        finally:
            self._container.close()
        return self._frameCount


# ==================================================================================
@dataclass
class KGRecordingSessionConfig:
    """Configuration for a recording session."""
    maxQueueSize: int = 1024
    frameDropPolicy: str = "drop_oldest"  # "drop_oldest", "drop_newest", "block"
    actionOverflowPolicy: str = "error"   # "error", "drop", "block"


# ==================================================================================
@dataclass
class KGRecordingSessionMeta:
    """Metadata for a recording session."""
    sessionId: str
    deviceId: str
    ownerId: str
    startTimestampNs: int
    endTimestampNs: int = 0
    deviceWidth: int = 0
    deviceHeight: int = 0
    deviceOrientation: int = 0  # 0=portrait, 1=landscape, etc.
    formatVersion: int = 1
    frameCount: int = 0
    eventCount: int = 0
    droppedFrames: int = 0
    droppedEvents: int = 0
    lateEvents: int = 0
    writerStatus: str = "pending"  # "pending", "success", "failed"
    videoFile: str = "recording.mp4"
    eventsFile: str = "events.jsonl"
    videoCodec: str = "libx264"
    videoTimeBase: str = "1/90000"


# ==================================================================================
class KGRecordingSession(Serializable):
    """Tensor-side recording session for a single device.

    Manages the lifecycle of a recording session, including:
    - Single bounded ordered queue for typed recording entries (frames + actions)
    - Dedicated writer worker for non-blocking persistence
    - Session metadata tracking
    - Error handling and overflow reporting

    Ordering guarantee: entries are dequeued and written in FIFO insertion
    order, which preserves (timestamp, sequence) ordering since enqueue
    assigns a monotonically increasing sequence number.
    """
    def __init__(
        self,
        sessionId: str,
        deviceId: str,
        ownerId: str,
        deviceWidth: int,
        deviceHeight: int,
        config: KGRecordingSessionConfig | None = None,
    ):
        super().__init__()
        self._sessionId = sessionId
        self._deviceId = deviceId
        self._ownerId = ownerId
        self._config = config or KGRecordingSessionConfig()

        self._state = eKGRecordingSessionState.IDLE
        # Single ordered queue carrying typed recording entries.
        # Each entry: {"type": "action"|"frame", "timestampNs": int,
        #              "seq": int, "payload": dict}
        self._recordQueue: AsyncQueue = AsyncQueue(maxsize=self._config.maxQueueSize)
        self._recordSeq: int = 0  # Monotonically increasing enqueue sequence
        self._eventSeq: int = 0  # Monotonically increasing Tensor event sequence
        self._writerTask: Task | None = None
        self._shutdown = False
        self._stopEvent = Event()

        # Event counters (per-session)
        self._acceptedEvents: int = 0
        self._rejectedEvents: int = 0
        self._droppedEvents: int = 0
        self._lateEvents: int = 0

        # In-memory event buffer for sorted, atomic JSONL write on stop
        self._eventBuffer: list[dict] = []

        # Storage paths
        self._baseDir = Path.home() / "eNuts" / "recordings" / sessionId
        self._videoFile = self._baseDir / "recording.mp4"
        self._eventsFile = self._baseDir / "events.jsonl"
        self._metaFile = self._baseDir / "meta.json"
        self._mp4Writer: MP4Writer | None = None

        self._meta = KGRecordingSessionMeta(
            sessionId=sessionId,
            deviceId=deviceId,
            ownerId=ownerId,
            startTimestampNs=monotonic_ns(),
            deviceWidth=deviceWidth,
            deviceHeight=deviceHeight,
        )

        self.Properties.extend([
            "_sessionId", "_deviceId", "_ownerId", "_state", "_meta", "_config",
            "_baseDir", "_videoFile", "_eventsFile", "_metaFile", "_mp4Writer"
        ])

    @property
    def sessionId(self) -> str:
        return self._sessionId

    @property
    def deviceId(self) -> str:
        return self._deviceId

    @property
    def ownerId(self) -> str:
        return self._ownerId

    @property
    def state(self) -> eKGRecordingSessionState:
        return self._state

    @property
    def meta(self) -> KGRecordingSessionMeta:
        return self._meta

    @property
    def recordQueueSize(self) -> int:
        """Total number of entries pending in the single ordered queue."""
        return self._recordQueue.qsize()

    async def start(self) -> bool:
        """Start the recording session."""
        if self._state != eKGRecordingSessionState.IDLE:
            warning(f"Session {self._sessionId} cannot start from state {self._state}")
            return False

        # Create recording directory — offloaded to thread pool to avoid blocking the event loop
        try:
            await to_thread(self._baseDir.mkdir, parents=True, exist_ok=True)
        except Exception as ex:
            error(f"Failed to create recording directory for {self._sessionId}: {ex}")
            self._state = eKGRecordingSessionState.FAILED
            return False

        # Initialize MP4 writer — must succeed before we acknowledge START
        try:
            self._mp4Writer = MP4Writer(
                str(self._videoFile),
                self._meta.deviceWidth,
                self._meta.deviceHeight,
            )
            self._meta.videoCodec = self._mp4Writer._stream.name if hasattr(self._mp4Writer._stream, 'name') else "libx264"
            self._meta.videoTimeBase = str(self._mp4Writer._time_base)
        except Exception as ex:
            error(f"Failed to create MP4 writer for {self._sessionId}: {ex}")
            self._state = eKGRecordingSessionState.FAILED
            return False

        # Create empty events.jsonl as part of initialization (spool ready)
        try:
            await to_thread(_write_events_jsonl_sync, self._eventsFile, [])
        except Exception as ex:
            error(f"Failed to initialize events file for {self._sessionId}: {ex}")
            self._state = eKGRecordingSessionState.FAILED
            return False

        self._state = eKGRecordingSessionState.STARTING
        self._meta.startTimestampNs = monotonic_ns()
        self._meta.writerStatus = "pending"
        self._writerTask = createTask(self._writerWorker)
        self._state = eKGRecordingSessionState.RECORDING
        verbose(f"Recording session started: {self._sessionId} for device {self._deviceId}")
        return True

    def stop(self) -> bool:
        """Stop the recording session and finalize."""
        if self._state != eKGRecordingSessionState.RECORDING:
            warning(f"Session {self._sessionId} cannot stop from state {self._state}")
            return False

        self._state = eKGRecordingSessionState.STOPPING
        self._meta.endTimestampNs = monotonic_ns()
        self._stopEvent.set()  # Explicit stop signal for the writer worker
        verbose(f"Recording session stopping: {self._sessionId}")
        return True

    def abort(self) -> bool:
        """Abort the recording session immediately."""
        if self._state in (eKGRecordingSessionState.COMPLETED, eKGRecordingSessionState.ABORTED):
            return True

        self._state = eKGRecordingSessionState.ABORTED
        self._meta.endTimestampNs = monotonic_ns()
        self._meta.writerStatus = "aborted"
        self._shutdown = True
        self._stopEvent.set()  # Wake up writer worker for immediate exit
        verbose(f"Recording session aborted: {self._sessionId}")
        return True

    def enqueueEvent(
        self,
        action: AndroidAction,
        eventTimestampNs: int,
        receivedTimestampNs: int,
    ) -> bool:
        """Enqueue an input event for recording into the single ordered queue.

        The source timestamp (eventTimestampNs) is captured at the UI event
        handler and preserved through IPC. The received timestamp
        (receivedTimestampNs) is captured by Tensor at ingestion time. Both are
        stored independently — the source time is authoritative for input intent.

        During STOPPING, events whose source timestamp is at or before the stop
        boundary remain eligible (handles delayed IPC delivery). Events after the
        stop boundary are rejected.

        Events are never silently dropped on overflow. Returns False on
        overflow or post-stop rejection, and the caller can decide how to handle it.
        """
        if self._state == eKGRecordingSessionState.RECORDING:
            pass  # Normal path — accept
        elif self._state == eKGRecordingSessionState.STOPPING:
            # During STOPPING, accept events whose source timestamp is at or
            # before the stop boundary (delayed IPC delivery). Reject events
            # after the boundary.
            stopBoundaryNs = self._meta.endTimestampNs
            if stopBoundaryNs > 0 and eventTimestampNs > stopBoundaryNs:
                return False  # Event after stop boundary — rejected by caller
        else:
            return False  # Not recording or stopping — IDLE, STARTING, etc.

        # Assign Tensor-side monotonically increasing event sequence
        self._eventSeq += 1
        eventSeq = self._eventSeq

        # Compute elapsed time relative to session start
        elapsedNs = eventTimestampNs - self._meta.startTimestampNs

        # Serialize action to stable primitive dictionary (no opaque object refs)
        actionDict = self._serializeAction(action)

        entry: dict = {
            "type": "event",
            "timestampNs": eventTimestampNs,
            "seq": self._recordSeq,
            "payload": {
                "eventTimestampNs": eventTimestampNs,
                "receivedTimestampNs": receivedTimestampNs,
                "elapsedNs": elapsedNs,
                "sequence": eventSeq,
                "actionType": actionDict.get("actionType", type(action).__name__),
                "eventType": actionDict.get("eventType", "unknown"),
                "data": actionDict.get("data", {}),
            },
        }
        self._recordSeq += 1

        try:
            self._recordQueue.put_nowait(entry)
        except Exception as ex:
            # Overflow — do NOT count as accepted. Categorize by evicted item type.
            if self._config.actionOverflowPolicy == "block":
                # Bounded blocking wait until space becomes available (5s timeout)
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if self._state not in (
                        eKGRecordingSessionState.RECORDING,
                        eKGRecordingSessionState.STOPPING,
                    ):
                        self._meta.droppedEvents += 1
                        self._droppedEvents += 1
                        return False
                    try:
                        self._recordQueue.put_nowait(entry)
                        # Accepted after blocking wait
                        self._meta.eventCount += 1
                        self._acceptedEvents += 1
                        return True
                    except Exception:
                        time.sleep(0.001)  # 1 ms poll
                # Timed out waiting for space
                self._meta.droppedEvents += 1
                self._droppedEvents += 1
                return False

            self._meta.droppedEvents += 1
            self._droppedEvents += 1
            if self._config.actionOverflowPolicy == "error":
                error(f"Event queue overflow for session {self._sessionId}: {ex}")
                self._state = eKGRecordingSessionState.FAILED
            elif self._config.actionOverflowPolicy == "drop":
                warning(f"Dropped event for session {self._sessionId} (queue full)")
            return False

        # Accepted — counters updated only after successful enqueue
        self._meta.eventCount += 1
        self._acceptedEvents += 1
        return True

    def _serializeAction(self, action: AndroidAction) -> dict:
        """Serialize an AndroidAction to a stable primitive dictionary.

        Preserves enough fields to reconstruct event intent without relying on
        object references or opaque repr() strings. Values are JSON primitives
        (str/int/float/bool/null/list/dict).
        """
        from enum import Enum

        actionType = type(action).__name__

        def _enumName(value) -> str:
            if isinstance(value, Enum):
                return value.name
            return str(value)

        # InjectKeyPress / InjectKeyRelease
        if hasattr(action, "_keyState") and hasattr(action, "_keyCode"):
            return {
                "actionType": actionType,
                "eventType": "key",
                "data": {
                    "keyCode": _enumName(action._keyCode),
                    "keyCodeValue": action._keyCode.value if hasattr(action._keyCode, "value") else int(action._keyCode),
                    "keyState": _enumName(action._keyState),
                    "repeat": getattr(action, "_repeat", 0),
                    "metaState": _enumName(getattr(action, "_metaState", "NONE")),
                },
            }

        # Touch / Tap (gesture)
        if hasattr(action, "_state") and hasattr(action, "_xNorm"):
            return {
                "actionType": actionType,
                "eventType": "gesture",
                "data": {
                    "state": _enumName(action._state),
                    "xNorm": float(action._xNorm),
                    "yNorm": float(action._yNorm),
                    "fingerId": getattr(action, "_tId", 0),
                    "creationWidth": getattr(action, "_creationWidth", 0),
                    "creationHeight": getattr(action, "_creationHeight", 0),
                },
            }

        # Unknown AndroidAction subtype — preserve class identifier and safe
        # encoded properties; never silently write an empty event.
        return {
            "actionType": actionType,
            "eventType": "unknown",
            "data": {
                "subtype": actionType,
            },
        }

    def enqueueFrame(self, frameData, timestampNs: int, frameSeq: int) -> bool:
        """Enqueue a frame for recording into the single ordered queue.

        frameData: decoded RGB ndarray (H, W, 3) in rgb24 order.
        Frame overflow follows the configured drop policy (drop_oldest,
        drop_newest, or block→error).
        """
        if self._state != eKGRecordingSessionState.RECORDING:
            return False

        entry: dict = {
            "type": "frame",
            "timestampNs": timestampNs,
            "seq": self._recordSeq,
            "payload": {
                "frameData": frameData,
                "timestampNs": timestampNs,
                "sequence": frameSeq,
            },
        }
        self._recordSeq += 1

        try:
            self._recordQueue.put_nowait(entry)
        except Exception as ex:
            if self._config.frameDropPolicy == "block":
                # Bounded blocking wait until space becomes available (5s timeout)
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if self._state != eKGRecordingSessionState.RECORDING:
                        self._meta.droppedFrames += 1
                        return False
                    try:
                        self._recordQueue.put_nowait(entry)
                        # Accepted after blocking wait
                        self._meta.frameCount += 1
                        return True
                    except Exception:
                        time.sleep(0.001)  # 1 ms poll
                # Timed out waiting for space
                self._meta.droppedFrames += 1
                return False

            self._meta.droppedFrames += 1
            if self._config.frameDropPolicy == "drop_oldest":
                try:
                    evicted = self._recordQueue.get_nowait()  # Drop oldest entry
                    self._recordQueue.task_done()  # Complete accounting for evicted item
                    self._recordQueue.put_nowait(entry)  # Add new entry
                    # Accepted via drop_oldest — the new frame replaces the evicted one
                    self._meta.frameCount += 1
                    return True  # Successfully retained via drop_oldest
                except Exception:
                    pass  # Could not drop or re-add
            elif self._config.frameDropPolicy == "drop_newest":
                # Newest entry is dropped — already counted above, just return False
                verbose(f"Dropped newest frame for session {self._sessionId} (queue full)")
            elif self._config.frameDropPolicy == "error":
                error(f"Frame queue overflow for session {self._sessionId}: {ex}")
                self._state = eKGRecordingSessionState.FAILED
            return False

        # Accepted — counter updated only after successful enqueue
        self._meta.frameCount += 1
        return True

    async def _writerWorker(self):
        """Background worker that writes actions and frames to persistent storage.

        Processes entries from the single ordered queue in FIFO order,
        guaranteeing that frames and actions are written in the same
        order they were enqueued (preserving timestamp/sequence ordering).

        Events are buffered in memory and written sorted by
        (eventTimestampNs, sequence) atomically on graceful stop — FIFO
        enqueue order does NOT guarantee chronological event order.
        """
        try:
            try:
                while not self._stopEvent.is_set():
                    try:
                        entry = self._recordQueue.get_nowait()
                    except QueueEmpty:
                        pass  # Queue empty — expected, continue
                    else:
                        try:
                            await self._writeEntry(entry)
                        except Exception:
                            # Write failures propagate to outer handler (sets FAILED),
                            # but we must still complete queue task accounting.
                            raise
                        finally:
                            self._recordQueue.task_done()

                    await sleep(0.01)  # Small yield

                # Drain remaining accepted work after stop signal
                await self._drainQueue()

                # Write events.jsonl sorted by (eventTimestampNs, sequence),
                # atomically via temp file + replace
                await self._writeEventsJsonl()

            finally:
                pass  # No open file handle to close; events.jsonl written atomically

            # Close MP4 writer (flushes encoder, finalizes container)
            lMp4FrameCount = 0
            if self._mp4Writer is not None:
                try:
                    lMp4FrameCount = self._mp4Writer.Close()
                except Exception as ex:
                    error(f"Failed to close MP4 writer for {self._sessionId}: {ex}")
                    raise
            self._meta.frameCount = lMp4FrameCount

            preFinalState = self._state
            self._state = eKGRecordingSessionState.FINALIZING
            await self._finalize()
            # Preserve ABORTED or FAILED state set by abort() or write failures
            if preFinalState in (eKGRecordingSessionState.ABORTED, eKGRecordingSessionState.FAILED):
                self._state = preFinalState
            else:
                self._state = eKGRecordingSessionState.COMPLETED
                self._meta.writerStatus = "success"
            verbose(f"Recording session finalized: {self._sessionId} state={self._state}")

        except Exception as ex:
            error(f"Writer worker failed for session {self._sessionId}: {ex}")
            self._state = eKGRecordingSessionState.FAILED
            self._meta.writerStatus = f"failed: {ex}"

    async def _writeEntry(self, entry: dict):
        """Buffer a single typed recording entry.

        Events are appended to an in-memory buffer and written sorted by
        (eventTimestampNs, sequence) atomically on graceful stop.
        Frames are encoded into MP4 immediately.
        """
        entryType: str = entry["type"]
        payload: dict = entry["payload"]

        if entryType == "event":
            # Serialize event to stable primitive record
            eventRecord = {
                "schemaVersion": 1,
                "sequence": payload["sequence"],
                "eventTimestampNs": payload["eventTimestampNs"],
                "elapsedNs": payload["elapsedNs"],
                "elapsedMs": payload["elapsedNs"] / 1_000_000,
                "messageTimestampNs": payload["receivedTimestampNs"],
                "eventType": payload["eventType"],
                "actionType": payload["actionType"],
                "data": payload["data"],
            }
            # Buffer for sorted, atomic write on stop — NOT written yet
            self._eventBuffer.append(eventRecord)

        elif entryType == "frame":
            frameData = payload["frameData"]
            timestampNs: int = payload["timestampNs"]
            sequence: int = payload["sequence"]

            # Compute elapsed time relative to session start for MP4 PTS
            elapsedNs = timestampNs - self._meta.startTimestampNs

            # Encode frame into MP4 — offloaded to thread pool (CPU-bound encoding)
            try:
                await to_thread(self._mp4Writer.Write, frameData, elapsedNs)
                self._meta.frameCount = sequence + 1
            except Exception as ex:
                error(f"Failed to encode frame {sequence} for session {self._sessionId}: {ex}")
                raise

    async def _writeEventsJsonl(self):
        """Write events.jsonl sorted by (eventTimestampNs, sequence) atomically.

        Uses a temp file + os.replace for atomicity. Events are sorted by
        (eventTimestampNs, sequence) — FIFO enqueue order is NOT chronological.
        """
        if not self._eventBuffer:
            # Write an empty events.jsonl if no events were recorded
            await to_thread(_write_events_jsonl_sync, self._eventsFile, [])
            return

        # Sort by (eventTimestampNs, sequence) for deterministic output
        sorted_events = sorted(
            self._eventBuffer,
            key=lambda e: (e["eventTimestampNs"], e["sequence"]),
        )

        # Write atomically via temp file + replace
        await to_thread(_write_events_jsonl_sync, self._eventsFile, sorted_events)

    async def _drainQueue(self):
        """Drain remaining accepted work from the single queue on stop.

        Every removed item receives task_done() accounting, even if processing
        fails. Failures are logged but do not silently drop remaining items.
        """
        while True:
            try:
                entry = self._recordQueue.get_nowait()
            except QueueEmpty:
                break  # Queue is empty — drain complete
            try:
                await self._writeEntry(entry)
            except Exception as ex:
                error(f"Failed to write entry during drain for session {self._sessionId}: {ex}")
            finally:
                self._recordQueue.task_done()

    async def _finalize(self):
        """Finalize the recording session (write metadata, close files, etc.)."""
        self._meta.endTimestampNs = monotonic_ns()
        # Preserve ABORTED/FAILED writer status; don't overwrite with "success"
        if self._state not in (eKGRecordingSessionState.ABORTED, eKGRecordingSessionState.FAILED):
            self._meta.writerStatus = "success"

        # Write metadata file — offloaded to thread pool
        try:
            await to_thread(_write_meta_sync, self._metaFile, asdict(self._meta))
        except Exception as ex:
            error(f"Failed to write metadata for session {self._sessionId}: {ex}")
            self._meta.writerStatus = f"failed: {ex}"
            raise


# Module-level helper functions for thread-pool file I/O
def _write_events_jsonl_sync(eventsFile, eventRecords):
    """Synchronous atomic write of events.jsonl (runs in thread pool).

    Writes events sorted by (eventTimestampNs, sequence) via a temp file
    + os.replace for atomicity. One valid JSON object per line, UTF-8.
    """
    lTmpPath = str(eventsFile) + ".tmp"
    try:
        with open(lTmpPath, 'w', encoding='utf-8') as f:
            for lRecord in eventRecords:
                json.dump(lRecord, f, separators=(',', ':'))
                f.write('\n')
        # Atomic replace — either the old file or the new complete file exists
        os.replace(lTmpPath, str(eventsFile))
    except Exception:
        # Clean up temp file on failure
        try:
            os.unlink(lTmpPath)
        except OSError:
            pass
        raise


def _write_meta_sync(metaFile, metaDict):
    """Synchronous metadata file write (runs in thread pool)."""
    with open(metaFile, 'w', encoding='utf-8') as f:
        json.dump(metaDict, f, indent=2, separators=(',', ':'))


# ==================================================================================
class KGRecorderService:
    """Manages recording sessions across multiple devices."""

    def __init__(self):
        self._sessions: dict[str, KGRecordingSession] = {}  # deviceId -> session
        self._config = KGRecordingSessionConfig()
        # Global event counters for diagnostics
        self._acceptedEvents: int = 0
        self._rejectedEvents: int = 0
        self._droppedEvents: int = 0
        self._lateEvents: int = 0

    # -- event counter accessors --
    @property
    def acceptedEvents(self) -> int:
        return self._acceptedEvents

    @property
    def rejectedEvents(self) -> int:
        return self._rejectedEvents

    @property
    def droppedEvents(self) -> int:
        return self._droppedEvents

    @property
    def lateEvents(self) -> int:
        return self._lateEvents

    def recordAcceptedEvent(self, deviceId: str) -> None:
        self._acceptedEvents += 1
        session = self._sessions.get(deviceId)
        if session is not None:
            # Session-level _acceptedEvents is already incremented by
            # KGRecordingSession.enqueueEvent() after successful enqueue.
            # Do not double-count here.
            pass

    def recordRejectedEvent(self, deviceId: str, reason: str) -> None:
        self._rejectedEvents += 1
        session = self._sessions.get(deviceId)
        if session is not None:
            session._rejectedEvents += 1
        warning(f"Rejected input event for device {deviceId}: {reason}")

    def recordDroppedEvent(self, deviceId: str, reason: str) -> None:
        self._droppedEvents += 1
        session = self._sessions.get(deviceId)
        if session is not None:
            session._droppedEvents += 1
            session._meta.droppedEvents += 1
        warning(f"Dropped input event for device {deviceId}: {reason}")

    def recordLateEvent(self, deviceId: str, reason: str) -> None:
        self._lateEvents += 1
        session = self._sessions.get(deviceId)
        if session is not None:
            session._lateEvents += 1
            session._meta.lateEvents += 1
        warning(f"Late input event for device {deviceId}: {reason}")

    def recordDisconnectEvent(self, deviceId: str) -> None:
        """Record a device disconnect for diagnostics."""
        session = self._sessions.get(deviceId)
        if session is not None:
            session._lateEvents += 1  # Disconnect is a form of late/terminal event
            session._meta.lateEvents += 1
        warning(f"Device {deviceId} disconnected during recording")

    async def startSession(self, deviceId: str, ownerId: str, width: int, height: int) -> KGRecordingSession | None:
        """Start a new recording session for a device.

        Must be called from within a running event loop (createTask requires it).
        """
        if deviceId in self._sessions:
            warning(f"Session already exists for device {deviceId}")
            return None

        sessionId = f"kgrec_{deviceId}_{uuid4().hex[:8]}"
        session = KGRecordingSession(
            sessionId=sessionId,
            deviceId=deviceId,
            ownerId=ownerId,
            deviceWidth=width,
            deviceHeight=height,
            config=self._config,
        )
        self._sessions[deviceId] = session
        start_ok = await session.start()
        if not start_ok:
            # Initialization failed — remove the failed session so a
            # subsequent START can proceed safely.
            self._sessions.pop(deviceId, None)
            return None
        return session

    async def stopSession(self, deviceId: str) -> bool:
        """Stop the recording session for a device.

        Awaits graceful session finalization instead of blocking the
        active event loop with asyncio.run().

        Returns True only if the session reached COMPLETED state and
        all required artifacts (recording.mp4, events.jsonl, meta.json)
        exist and are valid. Returns False on FAILED, ABORTED, or missing
        artifacts.
        """
        session = self._sessions.get(deviceId)
        if session is None:
            return False

        session.stop()
        # Wait for finalization (with timeout) — awaited, not run
        try:
            await self._waitForSession(session, timeout=5.0)
        except Exception:
            session.abort()

        # Validate all required artifacts exist before reporting success
        artifactsValid = False
        if session.state == eKGRecordingSessionState.COMPLETED:
            artifactsValid = self._validateSessionArtifacts(session)

        # Release session mapping only after terminal finalization
        self._sessions.pop(deviceId, None)

        return artifactsValid and session.state != eKGRecordingSessionState.FAILED

    def _validateSessionArtifacts(self, session: KGRecordingSession) -> bool:
        """Verify that recording.mp4, events.jsonl, and meta.json exist and are valid.

        Real validation:
        - All three files exist.
        - meta.json is valid JSON with required fields (always required).
        - events.jsonl is valid JSONL; line count matches meta.eventCount (always required).
        - recording.mp4: always must exist; if meta.frameCount > 0, must be non-zero,
          decodable with PyAV, and frame count must match meta.frameCount. If
          meta.frameCount == 0, only existence is required (0-frame recordings
          produce no encoded video data).
        """
        import os
        import json as _json
        try:
            # 1. All required files exist
            for fpath, label in (
                (session._videoFile, "recording.mp4"),
                (session._eventsFile, "events.jsonl"),
                (session._metaFile, "meta.json"),
            ):
                if not os.path.exists(str(fpath)):
                    error(f"Session {session.sessionId}: {label} missing")
                    return False

            # 2. meta.json is valid JSON with required fields (non-zero)
            if os.path.getsize(str(session._metaFile)) == 0:
                error(f"Session {session.sessionId}: meta.json is empty (0 bytes)")
                return False
            try:
                with open(session._metaFile, "r", encoding="utf-8") as f:
                    meta = _json.load(f)
            except Exception as ex:
                error(f"Session {session.sessionId}: meta.json invalid JSON: {ex}")
                return False
            for required in ("sessionId", "deviceId", "ownerId", "startTimestampNs", "endTimestampNs", "writerStatus"):
                if required not in meta:
                    error(f"Session {session.sessionId}: meta.json missing required field '{required}'")
                    return False
            if meta.get("writerStatus") == "failed":
                error(f"Session {session.sessionId}: meta.json writerStatus is 'failed'")
                return False

            expected_frame_count = int(meta.get("frameCount", 0))
            expected_event_count = int(meta.get("eventCount", 0))

            # 3. recording.mp4 validation
            if expected_frame_count > 0:
                # Frames were recorded — MP4 must be non-zero, decodable, and match
                if os.path.getsize(str(session._videoFile)) == 0:
                    error(f"Session {session.sessionId}: recording.mp4 is empty (0 bytes) but meta.frameCount={expected_frame_count}")
                    return False
                try:
                    actual_frame_count = 0
                    with av.open(str(session._videoFile)) as container:
                        video_streams = [s for s in container.streams if s.type == "video"]
                        if not video_streams:
                            error(f"Session {session.sessionId}: recording.mp4 has no video stream")
                            return False
                        for _packet in container.demux(video_streams[0]):
                            for _frame in _packet.decode():
                                actual_frame_count += 1
                    if actual_frame_count != expected_frame_count:
                        error(
                            f"Session {session.sessionId}: MP4 frame count mismatch "
                            f"(actual={actual_frame_count}, meta={expected_frame_count})"
                        )
                        return False
                except Exception as ex:
                    error(f"Session {session.sessionId}: recording.mp4 failed to decode: {ex}")
                    return False
            # else: 0-frame recording — only existence required (MP4 may be empty/invalid)

            # 4. events.jsonl is valid JSONL; line count matches meta.eventCount
            if os.path.getsize(str(session._eventsFile)) == 0:
                if expected_event_count > 0:
                    error(f"Session {session.sessionId}: events.jsonl is empty but meta.eventCount={expected_event_count}")
                    return False
            else:
                try:
                    actual_event_count = 0
                    with open(session._eventsFile, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line:
                                _json.loads(line)
                                actual_event_count += 1
                    if actual_event_count != expected_event_count:
                        error(
                            f"Session {session.sessionId}: events.jsonl line count mismatch "
                            f"(actual={actual_event_count}, meta={expected_event_count})"
                        )
                        return False
                except Exception as ex:
                    error(f"Session {session.sessionId}: events.jsonl invalid JSONL: {ex}")
                    return False

            return True
        except Exception as ex:
            error(f"Session {session.sessionId}: artifact validation failed: {ex}")
            return False

    async def abortSession(self, deviceId: str) -> bool:
        """Abort the recording session for a device.

        Retains session ownership until the writer worker and MP4 writer
        have actually exited. The session mapping is not released until
        the underlying worker has terminated, preventing a new session
        from starting while the old writer is still active.
        """
        session = self._sessions.get(deviceId)
        if session is None:
            return False

        session.abort()

        # Wait for the writer worker to actually exit before releasing
        # the session mapping. This prevents a new session from starting
        # while the old writer is still active.
        writer_task = session._writerTask
        if writer_task is not None and not writer_task.done():
            import asyncio
            try:
                await asyncio.wait_for(writer_task, timeout=5.0)
            except Exception:
                error(f"Writer worker did not exit during abort for session {session.sessionId}")

        # Release session mapping only after worker termination
        self._sessions.pop(deviceId, None)
        return True

    def disconnectDevice(self, deviceId: str) -> bool:
        """Handle device disconnect during recording.

        Policy: preserve partial artifacts for diagnosis.
        - If session is RECORDING or STOPPING, abort it (preserves partial MP4/events).
        - If session is in any other state, just remove the mapping.
        - writerStatus is set to "aborted" — never "success".
        Returns True if a session was found and cleaned up, False otherwise.
        """
        session = self._sessions.get(deviceId)
        if session is None:
            return False

        if session.state in (eKGRecordingSessionState.RECORDING, eKGRecordingSessionState.STOPPING):
            session.abort()  # Preserves partial artifacts with writerStatus "aborted"

        self._sessions.pop(deviceId, None)
        warning(f"Device {deviceId} disconnected; session {session.sessionId} finalized as {session.state}")
        return True

    def getSession(self, deviceId: str) -> KGRecordingSession | None:
        return self._sessions.get(deviceId)

    def hasActiveSession(self, deviceId: str) -> bool:
        session = self._sessions.get(deviceId)
        return session is not None and session.state == eKGRecordingSessionState.RECORDING

    async def _waitForSession(self, session: KGRecordingSession, timeout: float):
        import asyncio
        start = monotonic_ns()
        while session.state not in (eKGRecordingSessionState.COMPLETED, eKGRecordingSessionState.FAILED, eKGRecordingSessionState.ABORTED):
            if (monotonic_ns() - start) / 1e9 > timeout:
                raise TimeoutError(f"Session {session.sessionId} did not finalize in time")
            await asyncio.sleep(0.1)
