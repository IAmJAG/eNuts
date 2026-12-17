# ==================================================================================
# src/eNuts/services/recorder/__kgRecorderService.py
# ==================================================================================
from __future__ import annotations

from asyncio import Event, Queue as AsyncQueue, QueueEmpty, Task, sleep, to_thread
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from time import monotonic_ns
from typing import Optional
from uuid import uuid4
import json
import os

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
@dataclass
class KGRecordingSessionConfig:
    """Configuration for a recording session."""
    maxActionQueueSize: int = 1024
    maxFrameQueueSize: int = 64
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
    actionCount: int = 0
    droppedFrames: int = 0
    droppedActions: int = 0
    writerStatus: str = "pending"  # "pending", "success", "failed"


# ==================================================================================
class KGRecordingSession(Serializable):
    """Tensor-side recording session for a single device.

    Manages the lifecycle of a recording session, including:
    - Action and frame queues with bounded capacity
    - Dedicated writer worker for non-blocking persistence
    - Session metadata tracking
    - Error handling and overflow reporting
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
        self._actionQueue: AsyncQueue = AsyncQueue(maxsize=self._config.maxActionQueueSize)
        self._frameQueue: AsyncQueue = AsyncQueue(maxsize=self._config.maxFrameQueueSize)
        self._writerTask: Task | None = None
        self._shutdown = False
        self._stopEvent = Event()

        # Storage paths
        self._baseDir = Path.home() / "eNuts" / "recordings" / sessionId
        self._framesDir = self._baseDir / "frames"
        self._actionsFile = self._baseDir / "actions.jsonl"
        self._metaFile = self._baseDir / "meta.json"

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
            "_actionQueue", "_frameQueue", "_baseDir", "_framesDir", "_actionsFile", "_metaFile"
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
    def actionQueueSize(self) -> int:
        return self._actionQueue.qsize()

    @property
    def frameQueueSize(self) -> int:
        return self._frameQueue.qsize()

    async def start(self) -> bool:
        """Start the recording session."""
        if self._state != eKGRecordingSessionState.IDLE:
            warning(f"Session {self._sessionId} cannot start from state {self._state}")
            return False

        # Create directories — offloaded to thread pool to avoid blocking the event loop
        try:
            await to_thread(self._framesDir.mkdir, parents=True, exist_ok=True)
        except Exception as ex:
            error(f"Failed to create recording directories for {self._sessionId}: {ex}")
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

    def enqueueAction(self, action: AndroidAction, timestampNs: int) -> bool:
        """Enqueue an input action for recording."""
        if self._state != eKGRecordingSessionState.RECORDING:
            return False

        try:
            self._actionQueue.put_nowait({
                "action": action,
                "timestampNs": timestampNs,
                "sequence": self._meta.actionCount,
            })
            self._meta.actionCount += 1
            return True
        except Exception as ex:
            self._meta.droppedActions += 1
            if self._config.actionOverflowPolicy == "error":
                error(f"Action queue overflow for session {self._sessionId}: {ex}")
                self._state = eKGRecordingSessionState.FAILED
            elif self._config.actionOverflowPolicy == "drop":
                warning(f"Dropped action for session {self._sessionId} (queue full)")
            return False

    def enqueueFrame(self, frameData: bytes, timestampNs: int, frameSeq: int) -> bool:
        """Enqueue a frame for recording."""
        if self._state != eKGRecordingSessionState.RECORDING:
            return False

        try:
            self._frameQueue.put_nowait({
                "frameData": frameData,
                "timestampNs": timestampNs,
                "sequence": frameSeq,
            })
            self._meta.frameCount += 1
            return True
        except Exception as ex:
            self._meta.droppedFrames += 1
            if self._config.frameDropPolicy == "drop_oldest":
                try:
                    self._frameQueue.get_nowait()  # Drop oldest
                    self._frameQueue.put_nowait({
                        "frameData": frameData,
                        "timestampNs": timestampNs,
                        "sequence": frameSeq,
                    })
                except Exception:
                    pass
            elif self._config.frameDropPolicy == "error":
                error(f"Frame queue overflow for session {self._sessionId}: {ex}")
                self._state = eKGRecordingSessionState.FAILED
            return False

    async def _writerWorker(self):
        """Background worker that writes actions and frames to persistent storage."""
        try:
            # Open actions file for appending
            actionsFile = open(self._actionsFile, 'a', encoding='utf-8')

            try:
                while not self._stopEvent.is_set():
                    # Process actions
                    try:
                        actionItem = self._actionQueue.get_nowait()
                    except QueueEmpty:
                        pass  # Queue empty — expected, continue
                    else:
                        try:
                            await self._writeAction(actionItem, actionsFile)
                            self._actionQueue.task_done()
                        except Exception:
                            raise  # Write failures propagate to outer handler

                    # Process frames
                    try:
                        frameItem = self._frameQueue.get_nowait()
                    except QueueEmpty:
                        pass  # Queue empty — expected, continue
                    else:
                        try:
                            await self._writeFrame(frameItem)
                            self._frameQueue.task_done()
                        except Exception:
                            raise  # Write failures propagate to outer handler

                    await sleep(0.01)  # Small yield

                # Drain remaining accepted work after stop signal
                await self._drainQueues(actionsFile)

            finally:
                actionsFile.close()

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

    async def _writeAction(self, actionItem: dict, actionsFile):
        """Write a single action to the actions JSONL file."""
        action: AndroidAction = actionItem["action"]
        timestampNs = actionItem["timestampNs"]
        sequence = actionItem["sequence"]

        # Serialize action to dict
        actionDict = action.encode()
        actionDict["_timestampNs"] = timestampNs
        actionDict["_sequence"] = sequence
        actionDict["_elapsedMs"] = (timestampNs - self._meta.startTimestampNs) / 1_000_000

        # Write as JSON line — offloaded to thread pool to avoid blocking the event loop
        await to_thread(_write_action_sync, actionsFile, actionDict)

    async def _writeFrame(self, frameItem: dict):
        """Write a single frame as JPEG to the frames directory."""
        frameData = frameItem["frameData"]
        timestampNs = frameItem["timestampNs"]
        sequence = frameItem["sequence"]

        # Generate filename with sequence and timestamp
        filename = f"frame_{sequence:08d}_{timestampNs}.jpg"
        filepath = self._framesDir / filename

        # Write frame data — offloaded to thread pool to avoid blocking the event loop
        try:
            await to_thread(_write_frame_sync, filepath, frameData)
        except Exception as ex:
            error(f"Failed to write frame {filename} for session {self._sessionId}: {ex}")
            raise

    async def _drainQueues(self, actionsFile):
        """Drain remaining items from queues on stop."""
        while not self._actionQueue.empty():
            try:
                item = self._actionQueue.get_nowait()
                await self._writeAction(item, actionsFile)
                self._actionQueue.task_done()
            except Exception:
                break

        while not self._frameQueue.empty():
            try:
                item = self._frameQueue.get_nowait()
                await self._writeFrame(item)
                self._frameQueue.task_done()
            except Exception:
                break

    async def _finalize(self):
        """Finalize the recording session (write metadata, close files, etc.)."""
        self._meta.endTimestampNs = monotonic_ns()
        # Preserve ABORTED/FAILED writer status; don't overwrite with "success"
        if self._state not in (eKGRecordingSessionState.ABORTED, eKGRecordingSessionState.FAILED):
            self._meta.writerStatus = "success"

        # Write metadata file — offloaded to thread pool to avoid blocking the event loop
        try:
            await to_thread(_write_meta_sync, self._metaFile, asdict(self._meta))
        except Exception as ex:
            error(f"Failed to write metadata for session {self._sessionId}: {ex}")
            self._meta.writerStatus = f"failed: {ex}"
            raise


# Module-level helper functions for thread-pool file I/O
def _write_action_sync(actionsFile, actionDict):
    """Synchronous file write for a single action (runs in thread pool)."""
    json.dump(actionDict, actionsFile, separators=(',', ':'))
    actionsFile.write('\n')
    actionsFile.flush()


def _write_frame_sync(filepath, frameData):
    """Synchronous file write for a single frame (runs in thread pool)."""
    with open(filepath, 'wb') as f:
        f.write(frameData)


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
        await session.start()
        return session

    async def stopSession(self, deviceId: str) -> bool:
        """Stop the recording session for a device.

        Awaits graceful session finalization instead of blocking the
        active event loop with asyncio.run().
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
        finally:
            self._sessions.pop(deviceId, None)
        # Report failure if the session ended in FAILED state
        return session.state != eKGRecordingSessionState.FAILED

    def abortSession(self, deviceId: str) -> bool:
        """Abort the recording session for a device."""
        session = self._sessions.get(deviceId)
        if session is None:
            return False

        session.abort()
        self._sessions.pop(deviceId, None)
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
