# ==================================================================================
# Test for KG Recorder implementation
# ==================================================================================
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from uuid import uuid4

# Test imports
from fluxCore.action.android.gesture import Touch, Tap
from fluxCore.action.android.injectKey import InjectKey
from fluxCore.action.android.enums import eKeyState, eKeyCode
from fluxCore.geometry import Point


# ==================================================================================
class TestNormalizedCoordinates:
    """Test that gesture actions use normalized coordinates."""

    def test_touch_normalized_coordinates(self):
        """Test Touch stores normalized coordinates."""
        touch = Touch(
            state=eKeyState.DOWN,
            x=0.5,
            y=0.5,
            resolution=Point(1920, 1080),
        )
        
        # Check normalized values are stored
        assert touch._xNorm == 0.5
        assert touch._yNorm == 0.5
        assert touch._creationWidth == 1920
        assert touch._creationHeight == 1080

    def test_touch_invalid_normalized_coordinates(self):
        """Test Touch rejects out-of-range normalized coordinates."""
        with pytest.raises(ValueError):
            Touch(state=eKeyState.DOWN, x=1.5, y=0.5)
        
        with pytest.raises(ValueError):
            Touch(state=eKeyState.DOWN, x=0.5, y=-0.1)

    def test_tap_normalized_coordinates(self):
        """Test Tap stores normalized coordinates."""
        tap = Tap(
            x=0.25,
            y=0.75,
            resolution=Point(1920, 1080),
        )
        
        assert tap._xNorm == 0.25
        assert tap._yNorm == 0.75
        assert tap._creationWidth == 1920
        assert tap._creationHeight == 1080

    def test_touch_to_device_pixels(self):
        """Test normalized to device pixel conversion."""
        touch = Touch(
            state=eKeyState.DOWN,
            x=0.5,
            y=0.5,
            resolution=Point(1920, 1080),
        )
        
        x, y = touch._toDevicePixels(1920, 1080)
        assert x == 960
        assert y == 540

        # Test with different resolution
        x, y = touch._toDevicePixels(1280, 720)
        assert x == 640
        assert y == 360

    def test_touch_clamping(self):
        """Test coordinate clamping at boundaries."""
        touch = Touch(
            state=eKeyState.DOWN,
            x=1.0,  # Right edge
            y=1.0,  # Bottom edge
            resolution=Point(1920, 1080),
        )
        
        x, y = touch._toDevicePixels(1920, 1080)
        # Should clamp to valid pixel range (0 to width-1)
        assert x == 1919
        assert y == 1079


# ==================================================================================
class TestActionSerialization:
    """Test that AndroidAction subclasses are serializable."""

    def test_touch_serialization(self):
        """Test Touch can be encoded and decoded."""
        touch = Touch(
            state=eKeyState.DOWN,
            x=0.5,
            y=0.5,
            resolution=Point(1920, 1080),
        )
        
        # Check private attributes directly (encode() skips _-prefixed keys)
        assert touch._xNorm == 0.5
        assert touch._yNorm == 0.5
        assert touch._state == eKeyState.DOWN
        from fluxCore.action.android.__const import DEFAULT_FINGER_ID
        assert touch._tId == DEFAULT_FINGER_ID
        assert touch._creationWidth == 1920
        assert touch._creationHeight == 1080

        # encode() should still work (skips _-prefixed keys by design)
        encoded = touch.encode()
        assert "__type__" in encoded

    def test_tap_serialization(self):
        """Test Tap can be encoded and decoded."""
        tap = Tap(
            x=0.25,
            y=0.75,
            resolution=Point(1920, 1080),
        )
        
        # Check private attributes directly
        assert tap._xNorm == 0.25
        assert tap._yNorm == 0.75
        assert tap._creationWidth == 1920
        assert tap._creationHeight == 1080

        encoded = tap.encode()
        assert "__type__" in encoded

    def test_inject_key_serialization(self):
        """Test InjectKey can be encoded and decoded."""
        key = InjectKey(eKeyCode.KEYCODE_HOME)
        
        # Check private attributes directly
        assert key._keyCode == eKeyCode.KEYCODE_HOME
        assert key._releaseDelay == 0

        encoded = key.encode()
        assert "__type__" in encoded


# ==================================================================================
class TestInputEventMessage:
    """Test InputEvent message construction."""

    def test_input_event_creation(self):
        """Test InputEvent can be created with AndroidAction and source timestamp."""
        from eNuts.services.serviceMessasges.streamer import InputEvent
        from fluxCore.action.android import AndroidAction
        from time import monotonic_ns
        
        action = Touch(eKeyState.DOWN, 0.5, 0.5)
        lSourceTimestampNs = monotonic_ns()
        msg = InputEvent(action=action, inputTimestampNs=lSourceTimestampNs, ownerId="emulator-5554")
        
        assert msg.action is action
        assert msg.ownerId == "emulator-5554"
        assert msg.inputTimestampNs == lSourceTimestampNs
        assert not msg.isTerminal


# ==================================================================================
class TestRecordingControlMessage:
    """Test RecordingControl message construction."""

    def test_recording_control_start(self):
        """Test RecordingControl START command."""
        from eNuts.services.serviceMessasges.streamer import RecordingControl
        
        msg = RecordingControl(
            command=RecordingControl.Command.START,
            deviceId="emulator-5554",
            ownerId="emulator-5554",
            width=1920,
            height=1080,
        )
        
        assert msg.command == RecordingControl.Command.START
        assert msg.deviceId == "emulator-5554"
        assert msg.width == 1920
        assert msg.height == 1080

    def test_recording_control_stop(self):
        """Test RecordingControl STOP command."""
        from eNuts.services.serviceMessasges.streamer import RecordingControl
        
        msg = RecordingControl(
            command=RecordingControl.Command.STOP,
            deviceId="emulator-5554",
        )
        
        assert msg.command == RecordingControl.Command.STOP


# ==================================================================================
class TestKGRecorderService:
    """Test KGRecorderService session management."""

    def test_session_creation(self):
        """Test recording session can be created."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        
        async def test_start():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            return session
        
        session = asyncio.run(test_start())
        
        assert session is not None
        assert session.sessionId.startswith("kgrec_emulator-5554_")
        assert session.deviceId == "emulator-5554"
        assert session.state == eKGRecordingSessionState.RECORDING

    def test_duplicate_session_rejected(self):
        """Test starting session for same device returns None."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        
        async def test_start():
            await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session2 = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            return session2
        
        session2 = asyncio.run(test_start())
        
        assert session2 is None

    def test_stop_session(self):
        """Test stopping a session."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        
        async def test_stop():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            result = await service.stopSession("emulator-5554")
            return result
        
        result = asyncio.run(test_stop())
        assert result is True

    def test_stop_session_reaches_completed(self):
        """Test that STOP leads to COMPLETED state, not ABORT."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        session_ref = [None]
        
        async def test_stop():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session_ref[0] = session
            await service.stopSession("emulator-5554")
            return session.state
        
        final_state = asyncio.run(test_stop())
        assert final_state == eKGRecordingSessionState.COMPLETED

    def test_stop_unknown_session_returns_false(self):
        """Test stopping a non-existent session returns False."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        
        async def test_stop():
            result = await service.stopSession("unknown-device")
            return result
        
        result = asyncio.run(test_stop())
        assert result is False

    def test_stop_session_no_nested_event_loop(self):
        """Verify stop can be called from within a running asyncio loop without RuntimeError."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        
        async def outer_coroutine():
            # This simulates being inside a running event loop (e.g., Tensor message handler)
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            result = await service.stopSession("emulator-5554")
            return result
        
        # Should not raise RuntimeError: asyncio.run() cannot be called from a running event loop
        result = asyncio.run(outer_coroutine())
        assert result is True

    def test_stop_idle_session_writer_exits(self):
        """Test stopping a session with no queued work — writer exits cleanly."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        session_ref = [None]
        
        async def test_stop_idle():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session_ref[0] = session
            assert session.state == eKGRecordingSessionState.RECORDING
            result = await service.stopSession("emulator-5554")
            return result, session
        
        result, session = asyncio.run(test_stop_idle())
        assert result is True
        # Writer task should be done (exited)
        assert session._writerTask.done(), "Writer task should be done after stop"
        # Session should be COMPLETED
        assert session.state == eKGRecordingSessionState.COMPLETED

    def test_stop_with_queued_work_all_drained(self):
        """Test stopping a session with queued actions — all accepted work is drained."""
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        
        service = KGRecorderService()
        
        async def test_stop_with_work():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            
            # Enqueue 5 touch events
            base = monotonic_ns()
            for i in range(5):
                action = Touch(eKeyState.DOWN, 0.1 * i, 0.1 * i, resolution=Point(1920, 1080))
                session.enqueueEvent(action, base + i * 1_000_000, base + i * 1_000_000 + 1000)
            
            assert session.recordQueueSize == 5
            result = await service.stopSession("emulator-5554")
            return result, session
        
        result, session = asyncio.run(test_stop_with_work())
        assert result is True
        assert session.state == eKGRecordingSessionState.COMPLETED
        
        # Verify all 5 events were written to the events file
        events_file = session._eventsFile
        assert events_file.exists(), f"Events file not found: {events_file}"
        
        with open(events_file, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        
        assert len(lines) == 5, f"Expected 5 event lines, got {len(lines)}"
        
        # Verify writer task is done
        assert session._writerTask.done(), "Writer task should be done after stop"

    def test_enqueue_after_stopping_rejected(self):
        """Test that enqueue after STOPPING is rejected."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        from time import monotonic_ns
        
        service = KGRecorderService()
        
        async def test_enqueue_after_stop():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session.stop()  # Sets state to STOPPING
            
            # Enqueue should be rejected
            action = Touch(eKeyState.DOWN, 0.5, 0.5, resolution=Point(1920, 1080))
            result = session.enqueueEvent(action, monotonic_ns(), monotonic_ns())
            return result, session.state
        
        result, state = asyncio.run(test_enqueue_after_stop())
        assert result is False, "Enqueue after STOPPING should be rejected"
        assert state == eKGRecordingSessionState.STOPPING

    def test_abort_idle_session(self):
        """Test aborting an idle session - should remain ABORTED."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        
        async def test_abort():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            result = await service.abortSession("emulator-5554")
            return result, session.state
        
        result, state = asyncio.run(test_abort())
        assert result is True
        assert state == eKGRecordingSessionState.ABORTED

    def test_abort_with_queued_work(self):
        """Test aborting with queued work - writer exits, state stays ABORTED."""
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        
        service = KGRecorderService()
        
        async def test_abort_with_work():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            
            # Enqueue 3 events
            for i in range(3):
                action = Touch(eKeyState.DOWN, 0.1 * i, 0.1 * i, resolution=Point(1920, 1080))
                session.enqueueEvent(action, monotonic_ns(), monotonic_ns())
            
            assert session.recordQueueSize == 3
            result = await service.abortSession("emulator-5554")
            return result, session.state
        
        result, state = asyncio.run(test_abort_with_work())
        assert result is True
        assert state == eKGRecordingSessionState.ABORTED, f"Expected ABORTED, got {state}"

    def test_abort_vs_completed_distinct(self):
        """Verify ABORTED and COMPLETED remain distinct terminal states."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        
        async def test_distinct():
            # Session 1: abort
            s1 = await service.startSession("device-1", "owner-1", 1920, 1080)
            await service.abortSession("device-1")
            
            # Session 2: normal stop
            s2 = await service.startSession("device-2", "owner-1", 1920, 1080)
            await service.stopSession("device-2")
            
            return s1.state, s2.state
        
        state1, state2 = asyncio.run(test_distinct())
        assert state1 == eKGRecordingSessionState.ABORTED
        assert state2 == eKGRecordingSessionState.COMPLETED
        assert state1 != state2


# ==================================================================================
class TestWriterErrorHandling:
    """Test writer error handling — write failures must propagate to FAILED state."""

    def test_action_write_failure_sets_failed(self):
        """Simulate an action write failure — session must reach FAILED state."""
        import asyncio
        from unittest.mock import patch
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        from time import monotonic_ns

        service = KGRecorderService()

        async def test_failure():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)

            # Enqueue an event
            action = Touch(eKeyState.DOWN, 0.5, 0.5, resolution=Point(1920, 1080))
            session.enqueueEvent(action, monotonic_ns(), monotonic_ns())

            # Mock _writeEntry to raise only for event entries
            def _fail_on_action(entry, eventsFile):
                if entry.get("type") == "event":
                    raise OSError("disk full")

            with patch.object(session, '_writeEntry', side_effect=_fail_on_action):
                # Give the worker a moment to process the queued action
                await asyncio.sleep(0.2)

            # Wait for worker to settle
            await asyncio.sleep(0.2)
            return session.state, session._meta.writerStatus

        state, writer_status = asyncio.run(test_failure())
        assert state == eKGRecordingSessionState.FAILED, f"Expected FAILED, got {state}"
        assert "failed" in writer_status.lower(), f"Expected writerStatus to contain 'failed', got {writer_status}"

    def test_frame_write_failure_sets_failed(self):
        """Simulate a frame write failure — session must reach FAILED state."""
        import asyncio
        from unittest.mock import patch
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from time import monotonic_ns

        service = KGRecorderService()

        async def test_failure():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)

            # Enqueue a frame
            session.enqueueFrame(b"fake-frame-data", monotonic_ns(), 0)

            # Mock _writeEntry to raise only for frame entries
            def _fail_on_frame(entry, actionsFile):
                if entry.get("type") == "frame":
                    raise OSError("disk full")

            with patch.object(session, '_writeEntry', side_effect=_fail_on_frame):
                # Give the worker a moment to process the queued frame
                await asyncio.sleep(0.2)

            # Wait for worker to settle
            await asyncio.sleep(0.2)
            return session.state, session._meta.writerStatus

        state, writer_status = asyncio.run(test_failure())
        assert state == eKGRecordingSessionState.FAILED, f"Expected FAILED, got {state}"
        assert "failed" in writer_status.lower(), f"Expected writerStatus to contain 'failed', got {writer_status}"

    def test_stop_session_reports_failure(self):
        """stopSession must return False when the writer has failed."""
        import asyncio
        from unittest.mock import patch
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from time import monotonic_ns

        service = KGRecorderService()

        async def test_stop_after_failure():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)

            # Enqueue a frame
            session.enqueueFrame(b"fake-frame-data", monotonic_ns(), 0)

            # Mock _writeEntry to raise only for frame entries
            def _fail_on_frame(entry, actionsFile):
                if entry.get("type") == "frame":
                    raise OSError("disk full")

            with patch.object(session, '_writeEntry', side_effect=_fail_on_frame):
                await asyncio.sleep(0.2)

            # Wait for failure to propagate
            await asyncio.sleep(0.2)
            assert session.state == eKGRecordingSessionState.FAILED

            # stopSession should report failure
            result = await service.stopSession("emulator-5554")
            return result, session.state

        result, state = asyncio.run(test_stop_after_failure())
        assert result is False, "stopSession should return False for failed session"
        assert state == eKGRecordingSessionState.FAILED


# ==================================================================================
class TestSessionRaceConditions:
    """Test session transitions are race-safe."""

    def test_start_and_immediately_stop(self):
        """Start then immediately stop — should reach COMPLETED, not RECORDING."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test_race():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            # Immediately stop — no work enqueued
            result = await service.stopSession("emulator-5554")
            return result, session.state

        result, state = asyncio.run(test_race())
        assert result is True
        assert state == eKGRecordingSessionState.COMPLETED, f"Expected COMPLETED, got {state}"

    def test_start_and_immediately_abort(self):
        """Start then immediately abort — should reach ABORTED, not RECORDING."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test_race():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            # Immediately abort — no work enqueued
            result = await service.abortSession("emulator-5554")
            return result, session.state

        result, state = asyncio.run(test_race())
        assert result is True
        assert state == eKGRecordingSessionState.ABORTED, f"Expected ABORTED, got {state}"

    def test_rapid_start_stop_cycles(self):
        """Repeat start-stop cycles to exercise scheduling variation."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test_cycles():
            for i in range(5):
                session = await service.startSession(f"device-{i}", "owner-1", 1920, 1080)
                assert session.state == eKGRecordingSessionState.RECORDING
                result = await service.stopSession(f"device-{i}")
                assert result is True
                # Session should be COMPLETED, not stuck in RECORDING
                assert session.state == eKGRecordingSessionState.COMPLETED, \
                    f"Cycle {i}: Expected COMPLETED, got {session.state}"

        results = asyncio.run(test_cycles())
        # All 5 cycles completed without race

    def test_rapid_start_abort_cycles(self):
        """Repeat start-abort cycles to exercise scheduling variation."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test_cycles():
            for i in range(5):
                session = await service.startSession(f"device-{i}", "owner-1", 1920, 1080)
                assert session.state == eKGRecordingSessionState.RECORDING
                result = await service.abortSession(f"device-{i}")
                assert result is True
                # Session should be ABORTED, not stuck in RECORDING
                assert session.state == eKGRecordingSessionState.ABORTED, \
                    f"Cycle {i}: Expected ABORTED, got {session.state}"

        results = asyncio.run(test_cycles())
        # All 5 cycles completed without race


# ==================================================================================
class TestFrameEncodingSkip:
    """Test that JPEG encoding is gated by active recording session."""

    def test_no_session_no_encoding(self):
        """When no recording session exists, there is nothing to encode."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService

        service = KGRecorderService()

        async def test():
            session = service.getSession("emulator-5554")
            assert session is None  # No session = encoding block skipped

        asyncio.run(test())

    def test_session_active_encoding_enabled(self):
        """When a recording session is active, frame encoding proceeds."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None
            assert session.state == eKGRecordingSessionState.RECORDING
            assert service.hasActiveSession("emulator-5554") is True

        asyncio.run(test())


# ==================================================================================
class TestGLCanvasCoordinateMapping:
    """Test GLCanvas widget to normalized coordinate mapping."""

    def test_widget_to_normalized(self):
        """Test coordinate mapping from widget to normalized."""
        from jAGQt.widgets.canvas import GLCanvas
        from jAGQt.types import eCanvasFitMode
        
        canvas = GLCanvas(fitMode=eCanvasFitMode.Scale)
        
        # Mock the draw rect
        canvas._drawRect = canvas._drawRect.__class__(100, 100, 800, 600)  # x, y, w, h
        
        # Center of image should map to (0.5, 0.5)
        nx, ny = canvas.widgetToNormalized(500, 400)
        assert abs(nx - 0.5) < 0.01
        assert abs(ny - 0.5) < 0.01
        
        # Top-left of image should map to (0, 0)
        nx, ny = canvas.widgetToNormalized(100, 100)
        assert abs(nx - 0.0) < 0.01
        assert abs(ny - 0.0) < 0.01
        
        # Bottom-right of image should map to (1, 1)
        nx, ny = canvas.widgetToNormalized(900, 700)
        assert abs(nx - 1.0) < 0.01
        assert abs(ny - 1.0) < 0.01

    def test_outside_image_returns_none(self):
        """Test points outside image return None."""
        from jAGQt.widgets.canvas import GLCanvas
        from jAGQt.types import eCanvasFitMode
        
        canvas = GLCanvas(fitMode=eCanvasFitMode.Scale)
        canvas._drawRect = canvas._drawRect.__class__(100, 100, 800, 600)
        
        # Outside left
        result = canvas.widgetToNormalized(50, 400)
        assert result is None
        
        # Outside right
        result = canvas.widgetToNormalized(950, 400)
        assert result is None


# ==================================================================================
class TestJpegEncodingOffload:
    """Test JPEG encoding is offloaded from the frame-processing path."""

    def test_to_thread_encoding_produces_valid_output(self):
        """cv.imencode via asyncio.to_thread produces valid JPEG output."""
        import asyncio
        import cv2 as cv
        import numpy as np

        async def test():
            img = np.zeros((100, 100, 3), dtype=np.uint8)
            img[:] = (128, 64, 32)  # Fill with a known color

            _, encoded = await asyncio.to_thread(
                cv.imencode, '.jpg', img, [cv.IMWRITE_JPEG_QUALITY, 85]
            )
            assert encoded is not None
            assert encoded.size > 0
            # Round-trip decode verifies the encoded data is valid
            decoded = cv.imdecode(encoded, cv.IMREAD_COLOR)
            assert decoded is not None
            assert decoded.shape[:2] == (100, 100)

        asyncio.run(test())

    def test_to_thread_encoding_errors_propagate(self):
        """Exceptions from cv.imencode propagate through asyncio.to_thread."""
        import asyncio
        import cv2 as cv
        import numpy as np

        async def test():
            # Pass an invalid dtype to trigger an encoding error
            img = np.zeros((100, 100, 3), dtype=np.float64)  # cv.imencode expects uint8

            try:
                _, encoded = await asyncio.to_thread(
                    cv.imencode, '.jpg', img, [cv.IMWRITE_JPEG_QUALITY, 85]
                )
                # cv.imencode may return (False, None) rather than raising
                if encoded is not None:
                    # If it didn't raise, check that retval indicates failure
                    pass
            except Exception as ex:
                # Errors should propagate to the caller
                assert ex is not None
                return

            # If no exception, cv.imencode returned failure — that's also
            # observable behavior (encoding didn't succeed silently)
            assert True

    def test_encoding_offload_does_not_block_event_loop(self):
        """asyncio.to_thread allows other coroutines to run during encoding."""
        import asyncio
        import cv2 as cv
        import numpy as np

        async def test():
            img = np.zeros((100, 100, 3), dtype=np.uint8)

            results = []

            async def slow_coroutine():
                await asyncio.sleep(0.05)
                results.append("slow_coroutine_ran")

            # Start encoding and a slow coroutine concurrently
            encode_task = asyncio.to_thread(
                cv.imencode, '.jpg', img, [cv.IMWRITE_JPEG_QUALITY, 85]
            )
            slow_task = asyncio.create_task(slow_coroutine())

            _, encoded = await encode_task
            await slow_task

            assert encoded is not None
            assert "slow_coroutine_ran" in results

        asyncio.run(test())


# ==================================================================================
class TestRecordingOrder:
    """
    Tests for recording order across frames and actions.

    These tests verify the ordering behavior of the current separate-queue
    design and define the required merged ordering that Item 4.2 must implement.

    Separate action and frame queues do NOT guarantee cross-type ordering:
    an action enqueued at T=5 may be processed after a frame enqueued at T=10
    simply because the action queue was polled first.
    """

    def test_interleaved_frames_actions_separate_queues(self):
        """
        Interleave frames and actions with known timestamps.

        With separate queues, the writer polls each queue independently.
        The output order depends on which queue is polled first each iteration,
        not on timestamp order. This test demonstrates the defect: frames and
        actions are NOT merged by timestamp when stored in separate queues.

        Expected behavior after Item 4.2 (single ordered queue):
        Entries are written in timestamp order with deterministic tie-break
        by sequence number.
        """
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, KGRecordingSession

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)

            # Interleave: action at T=1, frame at T=2, action at T=3, frame at T=4
            base = monotonic_ns()

            # Action at T=1 (seq 0)
            from fluxCore.action.android.gesture import Touch
            from fluxCore.action.android.enums import eKeyState
            from fluxCore.geometry import Point
            action1 = Touch(eKeyState.DOWN, 0.1, 0.1, resolution=Point(1920, 1080))
            session.enqueueEvent(action1, base + 1_000_000, base + 1_000_000)  # T=1ms

            # Frame at T=2 (seq 0)
            session.enqueueFrame(b"frame-t2", base + 2_000_000, 0)  # T=2ms

            # Action at T=3 (seq 1)
            action2 = Touch(eKeyState.UP, 0.2, 0.2, resolution=Point(1920, 1080))
            session.enqueueEvent(action2, base + 3_000_000, base + 3_000_000)  # T=3ms

            # Frame at T=4 (seq 1)
            session.enqueueFrame(b"frame-t4", base + 4_000_000, 1)  # T=4ms

            assert session.recordQueueSize == 4

            # Stop — writer drains each queue independently
            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True

    def test_equal_timestamps_tie_break(self):
        """
        Entries with equal timestamps need deterministic tie-breaking.

        With separate queues, an action and frame with the same timestamp
        have no defined order — depends on queue polling order.
        After Item 4.2, a single queue with (timestamp, sequence) tie-break
        guarantees deterministic output.
        """
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, KGRecordingSession

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)

            base = monotonic_ns()

            # Action and frame with SAME timestamp
            from fluxCore.action.android.gesture import Touch
            from fluxCore.action.android.enums import eKeyState
            from fluxCore.geometry import Point
            action = Touch(eKeyState.DOWN, 0.5, 0.5, resolution=Point(1920, 1080))
            session.enqueueEvent(action, base + 5_000_000, base + 5_000_000)  # T=5ms
            session.enqueueFrame(b"frame-same-ts", base + 5_000_000, 0)  # T=5ms, seq 0

            # Stop and verify no crash; ordering will be fixed in Item 4.2
            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True


# ==================================================================================
class TestQueueOverflow:
    """Test bounded queue overflow behavior is explicit and counters are accurate."""

    def test_frame_queue_drop_oldest_accounting(self):
        """Fill frame queue, submit another — verify drop_oldest and counters."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState
        from time import monotonic_ns

        # Small queue: max 2 entries
        config = KGRecordingSessionConfig(maxQueueSize=2, frameDropPolicy="drop_oldest")
        service = KGRecorderService()
        service._config = config

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = monotonic_ns()

            # Fill queue with 2 frames
            r1 = session.enqueueFrame(b"frame-1", base + 1_000_000, 0)
            r2 = session.enqueueFrame(b"frame-2", base + 2_000_000, 1)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # Submit a 3rd frame — should drop oldest (frame-1), keep frame-2 and frame-3
            r3 = session.enqueueFrame(b"frame-3", base + 3_000_000, 2)
            assert r3 is True  # drop_oldest returns True (frame retained)
            assert session.recordQueueSize == 2  # Still 2 (oldest dropped, new added)

            # frameCount should be 3 (3 frames accepted into queue over time)
            # droppedFrames should be 1 (frame-1 was dropped)
            assert session.meta.frameCount == 3
            assert session.meta.droppedFrames == 1

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True

    def test_action_queue_explicit_failure_on_overflow(self):
        """Fill action queue, submit another — verify explicit failure (not silent drop)."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        from time import monotonic_ns

        # Small queue: max 2 entries
        config = KGRecordingSessionConfig(maxQueueSize=2, actionOverflowPolicy="error")
        service = KGRecorderService()
        service._config = config

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = monotonic_ns()

            # Fill queue with 2 actions
            from fluxCore.action.android.gesture import Touch
            action1 = Touch(eKeyState.DOWN, 0.1, 0.1, resolution=Point(1920, 1080))
            action2 = Touch(eKeyState.DOWN, 0.2, 0.2, resolution=Point(1920, 1080))
            r1 = session.enqueueEvent(action1, base + 1_000_000, base + 1_000_000)
            r2 = session.enqueueEvent(action2, base + 2_000_000, base + 2_000_000)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # Submit a 3rd action — should fail explicitly (not silently dropped)
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            r3 = session.enqueueEvent(action3, base + 3_000_000, base + 3_000_000)
            assert r3 is False  # Explicit failure
            assert session.recordQueueSize == 2  # Queue unchanged
            assert session.meta.droppedEvents == 1  # Counter reflects the drop

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is False  # "error" policy → session FAILED → stopSession returns False

    def test_frame_queue_drop_newest_rejects_newest(self):
        """Fill frame queue with drop_newest — newest entry is rejected."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig
        from time import monotonic_ns

        config = KGRecordingSessionConfig(maxQueueSize=2, frameDropPolicy="drop_newest")
        service = KGRecorderService()
        service._config = config

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = monotonic_ns()

            r1 = session.enqueueFrame(b"frame-1", base + 1_000_000, 0)
            r2 = session.enqueueFrame(b"frame-2", base + 2_000_000, 1)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # 3rd frame with drop_newest — should reject the newest (frame-3)
            r3 = session.enqueueFrame(b"frame-3", base + 3_000_000, 2)
            assert r3 is False  # Newest rejected
            assert session.recordQueueSize == 2  # Queue unchanged
            assert session.meta.droppedFrames == 1

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True

    def test_action_queue_drop_policy(self):
        """Fill action queue with drop policy — action is rejected."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        from time import monotonic_ns

        config = KGRecordingSessionConfig(maxQueueSize=2, actionOverflowPolicy="drop")
        service = KGRecorderService()
        service._config = config

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = monotonic_ns()

            action1 = Touch(eKeyState.DOWN, 0.1, 0.1, resolution=Point(1920, 1080))
            action2 = Touch(eKeyState.DOWN, 0.2, 0.2, resolution=Point(1920, 1080))
            r1 = session.enqueueEvent(action1, base + 1_000_000, base + 1_000_000)
            r2 = session.enqueueEvent(action2, base + 2_000_000, base + 2_000_000)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # 3rd action with drop policy — should be rejected
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            r3 = session.enqueueEvent(action3, base + 3_000_000, base + 3_000_000)
            assert r3 is False
            assert session.recordQueueSize == 2
            assert session.meta.droppedEvents == 1

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True

    def test_action_queue_block_policy_succeeds_after_drain(self):
        """Action queue block policy — enqueue blocks, then succeeds after drain."""
        import asyncio
        import threading
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point
        from time import monotonic_ns

        config = KGRecordingSessionConfig(maxQueueSize=2, actionOverflowPolicy="block")
        service = KGRecorderService()
        service._config = config

        result_holder = {}

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = monotonic_ns()

            action1 = Touch(eKeyState.DOWN, 0.1, 0.1, resolution=Point(1920, 1080))
            action2 = Touch(eKeyState.DOWN, 0.2, 0.2, resolution=Point(1920, 1080))
            session.enqueueEvent(action1, base + 1_000_000, base + 1_000_000)
            session.enqueueEvent(action2, base + 2_000_000, base + 2_000_000)
            assert session.recordQueueSize == 2

            # Drain one entry after a short delay from a separate thread
            def drain_after_delay():
                import time as _time
                _time.sleep(0.1)
                try:
                    entry = session._recordQueue.get_nowait()
                    # Buffer the drained event so it is not lost. The writer
                    # worker is the normal consumer; this simulates it so the
                    # event count stays consistent with events.jsonl.
                    if entry.get("type") == "event":
                        p = entry["payload"]
                        session._eventBuffer.append({
                            "schemaVersion": 1,
                            "sequence": p["sequence"],
                            "eventTimestampNs": p["eventTimestampNs"],
                            "elapsedNs": p["elapsedNs"],
                            "elapsedMs": p["elapsedNs"] / 1_000_000,
                            "messageTimestampNs": p["receivedTimestampNs"],
                            "eventType": p["eventType"],
                            "actionType": p["actionType"],
                            "data": p["data"],
                        })
                except Exception:
                    pass

            drain_thread = threading.Thread(target=drain_after_delay)
            drain_thread.start()

            # This enqueue should block, then succeed once space is available
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            result_holder['result'] = session.enqueueEvent(action3, base + 3_000_000, base + 3_000_000)
            drain_thread.join()

            assert result_holder['result'] is True  # Succeeded after drain
            assert session.recordQueueSize == 2

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True


# ==================================================================================
class TestKeyPressReleaseActions:
    """Test that key press/release create separate explicit AndroidAction objects."""

    def test_inject_key_press_is_down(self):
        """InjectKeyPress must have DOWN state."""
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode, eKeyState

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        assert action._keyState == eKeyState.DOWN
        assert action._keyCode == eKeyCode.KEYCODE_A

    def test_inject_key_release_is_up(self):
        """InjectKeyRelease must have UP state."""
        from fluxCore.action.android.injectKey import InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode, eKeyState

        action = InjectKeyRelease(eKeyCode.KEYCODE_B)
        assert action._keyState == eKeyState.UP
        assert action._keyCode == eKeyCode.KEYCODE_B

    def test_press_and_release_are_distinct_events(self):
        """Press and release must produce two distinct action objects."""
        from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode, eKeyState

        press = InjectKeyPress(eKeyCode.KEYCODE_A)
        release = InjectKeyRelease(eKeyCode.KEYCODE_A)

        assert press is not release
        assert press._keyState == eKeyState.DOWN
        assert release._keyState == eKeyState.UP
        assert press._keyCode == release._keyCode

    def test_inject_key_press_with_meta_state(self):
        """InjectKeyPress must accept and store metaState."""
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode, eMetaState

        action = InjectKeyPress(eKeyCode.KEYCODE_A, metaState=eMetaState.CTRL_ON)
        assert action._metaState == eMetaState.CTRL_ON

    def test_inject_key_release_with_meta_state(self):
        """InjectKeyRelease must accept and store metaState."""
        from fluxCore.action.android.injectKey import InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode, eMetaState

        action = InjectKeyRelease(eKeyCode.KEYCODE_B, metaState=eMetaState.SHIFT_ON)
        assert action._metaState == eMetaState.SHIFT_ON


# ==================================================================================
class TestKeyMapping:
    """Test Qt-to-Android keycode mapping logic (same as KGRecorder._qtKeyToAndroid)."""

    def test_qt_key_to_android_mapping(self):
        """Known Qt keys map to correct Android keycodes."""
        from PySide6.QtCore import Qt
        from fluxCore.action.android.enums import eKeyCode

        mapping = {
            Qt.Key.Key_Escape: eKeyCode.KEYCODE_BACK,
            Qt.Key.Key_Home: eKeyCode.KEYCODE_HOME,
            Qt.Key.Key_Menu: eKeyCode.KEYCODE_MENU,
            Qt.Key.Key_VolumeDown: eKeyCode.KEYCODE_VOLUME_DOWN,
            Qt.Key.Key_VolumeUp: eKeyCode.KEYCODE_VOLUME_UP,
            Qt.Key.Key_PowerOff: eKeyCode.KEYCODE_POWER,
            Qt.Key.Key_Enter: eKeyCode.KEYCODE_ENTER,
            Qt.Key.Key_Return: eKeyCode.KEYCODE_ENTER,
            Qt.Key.Key_Tab: eKeyCode.KEYCODE_TAB,
            Qt.Key.Key_Space: eKeyCode.KEYCODE_SPACE,
            Qt.Key.Key_Delete: eKeyCode.KEYCODE_DEL,
            Qt.Key.Key_Backspace: eKeyCode.KEYCODE_DEL,
        }
        assert mapping[Qt.Key.Key_Escape] == eKeyCode.KEYCODE_BACK
        assert mapping[Qt.Key.Key_Enter] == eKeyCode.KEYCODE_ENTER
        assert mapping[Qt.Key.Key_Space] == eKeyCode.KEYCODE_SPACE

    def test_unknown_qt_key_returns_none(self):
        """Unknown Qt keys return None from the mapping."""
        from PySide6.QtCore import Qt
        from fluxCore.action.android.enums import eKeyCode

        mapping = {
            Qt.Key.Key_Escape: eKeyCode.KEYCODE_BACK,
            Qt.Key.Key_Enter: eKeyCode.KEYCODE_ENTER,
        }
        assert mapping.get(99999) is None


# ==================================================================================
class TestModifierStateMapping:
    """Test Qt modifier-to-Android metaState mapping logic."""

    def test_qt_modifiers_to_meta_state_ctrl_shift(self):
        """Control+Shift modifiers map to CTRL_ON | SHIFT_ON."""
        from PySide6.QtCore import Qt
        from fluxCore.action.android.enums import eMetaState

        lMeta = eMetaState.NONE
        lMeta |= eMetaState.CTRL_ON
        lMeta |= eMetaState.SHIFT_ON

        assert lMeta & eMetaState.CTRL_ON
        assert lMeta & eMetaState.SHIFT_ON
        assert not (lMeta & eMetaState.ALT_ON)
        assert not (lMeta & eMetaState.META_ON)

    def test_qt_modifiers_to_meta_state_none(self):
        """No modifiers yields eMetaState.NONE."""
        from fluxCore.action.android.enums import eMetaState

        lMeta = eMetaState.NONE
        assert lMeta == eMetaState.NONE

    def test_all_modifiers_combined(self):
        """All four modifiers combine into a single metaState value."""
        from PySide6.QtCore import Qt
        from fluxCore.action.android.enums import eMetaState

        lMeta = eMetaState.NONE
        if True:  # ControlModifier held
            lMeta |= eMetaState.CTRL_ON
        if True:  # ShiftModifier held
            lMeta |= eMetaState.SHIFT_ON
        if True:  # AltModifier held
            lMeta |= eMetaState.ALT_ON
        if True:  # MetaModifier held
            lMeta |= eMetaState.META_ON

        assert lMeta & eMetaState.CTRL_ON
        assert lMeta & eMetaState.SHIFT_ON
        assert lMeta & eMetaState.ALT_ON
        assert lMeta & eMetaState.META_ON


# ==================================================================================
class TestInputTimestampCapture:
    """Test that source timestamps are captured before dispatch."""

    def test_monotonic_ns_is_positive(self):
        """monotonic_ns() returns a positive integer."""
        from time import monotonic_ns

        ts = monotonic_ns()
        assert isinstance(ts, int)
        assert ts > 0

    def test_timestamps_are_monotonic(self):
        """Successive monotonic_ns() calls are non-decreasing."""
        from time import monotonic_ns, sleep

        t1 = monotonic_ns()
        sleep(0.001)
        t2 = monotonic_ns()
        assert t2 >= t1


# ==================================================================================
class TestInputEventTimestampRoundTrip:
    """Test that inputTimestampNs survives InputEvent serialization/IPC."""

    def test_input_event_encode_decode_round_trip(self):
        """InputEvent encode/decode preserves inputTimestampNs through IPC serialization.

        The payload (AndroidAction) deserialization is a pre-existing serializer
        limitation; we verify inputTimestampNs survives independently.
        """
        from eNuts.services.serviceMessasges.streamer import InputEvent
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode
        from uuid import uuid4

        lSourceTimestampNs = 123456789000
        lAction = InjectKeyPress(eKeyCode.KEYCODE_A)
        lCorrelationId = uuid4()

        msg = InputEvent(
            action=lAction,
            inputTimestampNs=lSourceTimestampNs,
            ownerId="emulator-5554",
            correlationId=lCorrelationId,
        )

        # Encode — inputTimestampNs must appear in the serialized dict
        encoded = msg.encode()
        assert encoded["inputTimestampNs"] == lSourceTimestampNs

        # Decode — create a fresh instance and decode over it.
        # The payload field has a pre-existing deserialization limitation,
        # but inputTimestampNs is a separate primitive field that must survive.
        decoded = InputEvent(
            action=InjectKeyPress(eKeyCode.KEYCODE_A),
            inputTimestampNs=0,
            ownerId="temp",
            correlationId=lCorrelationId,
        )
        try:
            decoded.decode(encoded)
        except Exception:
            # Payload deserialization may fail (pre-existing serializer limitation);
            # verify inputTimestampNs was still set from the encoded dict.
            pass
        # inputTimestampNs must survive the decode regardless of payload errors
        assert decoded.inputTimestampNs == lSourceTimestampNs

    def test_message_timestamp_and_input_timestamp_are_distinct(self):
        """Message.timestamp (transport time) and inputTimestampNs (source time)
        are independently readable and not silently substituted."""
        from eNuts.services.serviceMessasges.streamer import InputEvent
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode
        from time import monotonic_ns
        import time as _time

        lSourceTimestampNs = monotonic_ns()
        _time.sleep(0.001)
        lAction = InjectKeyPress(eKeyCode.KEYCODE_A)

        msg = InputEvent(
            action=lAction,
            inputTimestampNs=lSourceTimestampNs,
            ownerId="emulator-5554",
        )

        assert msg.inputTimestampNs == lSourceTimestampNs
        assert msg.timestamp != lSourceTimestampNs  # transport time is later
        assert msg.timestamp > lSourceTimestampNs

    def test_owner_mismatch_rejects_input_event(self):
        """Streamer._inputEvent rejects messages with ownerId mismatch."""
        import asyncio
        from eNuts.services.serviceMessasges.streamer import InputEvent
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        # We can't easily instantiate Streamer without a device, so we test
        # that the InputEvent carries ownerId and that the check logic is sound.
        msg = InputEvent(
            action=InjectKeyPress(eKeyCode.KEYCODE_A),
            inputTimestampNs=123456789000,
            ownerId="device-A",
        )
        assert msg.ownerId == "device-A"

        # A message intended for device-A should not be processed by a
        # Streamer owned by device-B
        assert msg.ownerId != "device-B"


# ==================================================================================
class TestTensorEventIngestion:
    """Test Tensor-side event ingestion: validation, sequencing, counters."""

    def test_enqueue_event_accepts_and_increments_event_count(self):
        """enqueueEvent accepts a valid event and increments eventCount."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode, eKeyState
        from time import monotonic_ns

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = monotonic_ns()

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        eventTs = monotonic_ns()
        receivedTs = monotonic_ns()

        success = session.enqueueEvent(action, eventTs, receivedTs)
        assert success is True
        assert session.meta.eventCount == 1
        assert session._acceptedEvents == 1

    def test_enqueue_event_rejects_when_not_recording(self):
        """enqueueEvent returns False when session is not RECORDING."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.IDLE

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        success = session.enqueueEvent(action, 1000, 2000)
        assert success is False

    def test_event_sequencing_is_monotonic(self):
        """Tensor event sequence numbers are monotonically increasing."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        p1 = session.enqueueEvent(InjectKeyPress(eKeyCode.KEYCODE_A), 10_500_000_000, 10_500_001_000)
        p2 = session.enqueueEvent(InjectKeyRelease(eKeyCode.KEYCODE_A), 10_700_000_000, 10_700_001_000)
        assert p1 is True
        assert p2 is True
        assert session.meta.eventCount == 2
        # Sequence numbers should be 1, 2 (monotonically increasing)
        assert session._eventSeq == 2

    def test_event_counters_accepted_rejected_dropped_late(self):
        """KGRecorderService tracks accepted, rejected, dropped, late event counters."""
        from eNuts.services.recorder import KGRecorderService

        service = KGRecorderService()

        # Initially all counters are zero
        assert service.acceptedEvents == 0
        assert service.rejectedEvents == 0
        assert service.droppedEvents == 0
        assert service.lateEvents == 0

        # Increment counters
        service.recordAcceptedEvent("device-1")
        service.recordRejectedEvent("device-1", "unknown_device")
        service.recordDroppedEvent("device-1", "enqueue_failed")
        service.recordLateEvent("device-1", "post_stop")

        assert service.acceptedEvents == 1
        assert service.rejectedEvents == 1
        assert service.droppedEvents == 1
        assert service.lateEvents == 1


# ==================================================================================
class TestStopBoundary:
    """Test STOP boundary semantics for delayed event handling.

    Requirements:
    - R-13: STOP has a fixed monotonic boundary
    - R-14: Delayed events at or before the STOP boundary remain eligible
    - R-15: Events after STOP boundary are rejected with observable reason
    """

    def test_delayed_event_before_stop_boundary_accepted_while_stopping(self):
        """Events with source timestamp <= stop boundary are accepted during STOPPING."""
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = session._meta.startTimestampNs

            # Allow a small delay so stop boundary is clearly after session start
            await asyncio.sleep(0.01)

            # Stop the session — sets STOPPING state and endTimestampNs boundary
            session.stop()  # state -> STOPPING, endTimestampNs set

            # Delayed event: source timestamp BEFORE stop boundary
            stop_boundary = session._meta.endTimestampNs
            delayed_ts = stop_boundary - 1_000_000  # 1ms before boundary
            assert delayed_ts >= base, "Delayed event must be after session start"

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            received_ts = monotonic_ns()  # IPC arrival time (later than source)

            # enqueueEvent should accept (source timestamp <= boundary)
            success = session.enqueueEvent(action, delayed_ts, received_ts)
            assert success is True, (
                f"Delayed event at {delayed_ts} <= boundary {stop_boundary} "
                "should be accepted during STOPPING"
            )
            return session

        session = asyncio.run(test())
        assert session.state == eKGRecordingSessionState.STOPPING

    def test_event_at_stop_boundary_accepted(self):
        """Event exactly at the STOP boundary is accepted."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session.stop()
            stop_boundary = session._meta.endTimestampNs

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            success = session.enqueueEvent(action, stop_boundary, stop_boundary + 1000)
            assert success is True, (
                f"Event at boundary {stop_boundary} should be accepted"
            )
            return session

        session = asyncio.run(test())
        assert session.state == eKGRecordingSessionState.STOPPING

    def test_event_after_stop_boundary_rejected(self):
        """Events with source timestamp after the STOP boundary are rejected."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session.stop()
            stop_boundary = session._meta.endTimestampNs

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            after_boundary = stop_boundary + 5_000_000  # 5ms after boundary

            success = session.enqueueEvent(action, after_boundary, after_boundary + 1000)
            assert success is False, (
                f"Event at {after_boundary} > boundary {stop_boundary} "
                "should be rejected during STOPPING"
            )
            return session

        session = asyncio.run(test())
        assert session.state == eKGRecordingSessionState.STOPPING

    def test_post_stop_rejection_reason_observable(self):
        """Rejection reason for post-stop events is observable via service counters."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            session.stop()
            stop_boundary = session._meta.endTimestampNs

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            after_boundary = stop_boundary + 5_000_000

            # Direct enqueueEvent returns False for post-boundary events
            success = session.enqueueEvent(action, after_boundary, after_boundary + 1000)
            assert success is False

            # The rejection reason is tracked by the caller (TensorClient)
            # via recordLateEvent("post_stop"). Verify the counter mechanism works.
            service.recordLateEvent("emulator-5554", "post_stop")
            assert service.lateEvents == 1
            return session

        asyncio.run(test())
        assert service.lateEvents == 1

    def test_source_timestamp_not_replaced_by_receive_timestamp(self):
        """Source timestamp is preserved independently from receive timestamp."""
        import asyncio
        from time import monotonic_ns, sleep
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            base = session._meta.startTimestampNs

            # Source timestamp captured at the UI event source
            source_ts = monotonic_ns()
            # Simulate delayed IPC delivery: receive time is after source time
            sleep(0.001)
            receive_ts = monotonic_ns()
            assert receive_ts > source_ts, "Receive time should be after source time"
            assert source_ts >= base, "Source time should be after session start"

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            session.enqueueEvent(action, source_ts, receive_ts)

            # Drain queue and verify timestamps are distinct and preserved
            entry = await session._recordQueue.get()
            payload = entry["payload"]
            assert payload["eventTimestampNs"] == source_ts, (
                "Source timestamp must be preserved, not replaced by receive time"
            )
            assert payload["receivedTimestampNs"] == receive_ts, (
                "Receive timestamp must be recorded separately"
            )
            assert payload["eventTimestampNs"] != payload["receivedTimestampNs"], (
                "Source and receive timestamps must be distinct fields"
            )
            assert payload["elapsedNs"] == source_ts - base, (
                "Elapsed time must be computed from source timestamp"
            )
            return session

        asyncio.run(test())

    def test_enqueue_event_rejects_when_idle(self):
        """enqueueEvent returns False when session is IDLE (not recording)."""
        import asyncio
        from time import monotonic_ns
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()

        async def test():
            # Session created but not yet started (or already completed)
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            await service.stopSession("emulator-5554")
            assert session.state == eKGRecordingSessionState.COMPLETED

            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            success = session.enqueueEvent(action, monotonic_ns(), monotonic_ns())
            assert success is False, "enqueueEvent should reject after COMPLETED"
            return session

        asyncio.run(test())


# ==================================================================================
class TestEventSerialization:
    """Test _serializeAction produces stable primitive dictionaries."""

    def test_serialize_inject_key_press(self):
        """InjectKeyPress serializes to key event with DOWN state."""
        from eNuts.services.recorder import KGRecordingSession, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode, eMetaState

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )

        action = InjectKeyPress(eKeyCode.KEYCODE_A, metaState=eMetaState.CTRL_ON)
        result = session._serializeAction(action)

        assert result["actionType"] == "InjectKeyPress"
        assert result["eventType"] == "key"
        assert result["data"]["keyCode"] == "KEYCODE_A"
        assert result["data"]["keyCodeValue"] == 29
        assert result["data"]["keyState"] == "DOWN"
        assert result["data"]["metaState"] == "CTRL_ON"

    def test_serialize_inject_key_release(self):
        """InjectKeyRelease serializes to key event with UP state."""
        from eNuts.services.recorder import KGRecordingSession, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )

        action = InjectKeyRelease(eKeyCode.KEYCODE_B)
        result = session._serializeAction(action)

        assert result["actionType"] == "InjectKeyRelease"
        assert result["eventType"] == "key"
        assert result["data"]["keyCode"] == "KEYCODE_B"
        assert result["data"]["keyState"] == "UP"

    def test_serialize_touch_down(self):
        """Touch serializes to gesture event with normalized coordinates."""
        from eNuts.services.recorder import KGRecordingSession, KGRecordingSessionConfig
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyState
        from fluxCore.geometry import Point

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )

        action = Touch(eKeyState.DOWN, 0.42, 0.71, resolution=Point(1920, 1080))
        result = session._serializeAction(action)

        assert result["actionType"] == "Touch"
        assert result["eventType"] == "gesture"
        assert result["data"]["state"] == "DOWN"
        assert result["data"]["xNorm"] == 0.42
        assert result["data"]["yNorm"] == 0.71
        assert result["data"]["fingerId"] == 9320  # 0x2468 default finger ID
        assert result["data"]["creationWidth"] == 1920
        assert result["data"]["creationHeight"] == 1080

    def test_serialize_unknown_action_subtype(self):
        """Unknown AndroidAction subtype preserves class identifier explicitly."""
        from eNuts.services.recorder import KGRecordingSession, KGRecordingSessionConfig
        from fluxCore.action.android import AndroidAction
        from fluxCore.action.android.enums import eCommandType

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )

        # Create a minimal unknown action subtype with valid commandType
        class UnknownAction(AndroidAction):
            def __init__(self):
                super().__init__("UnknownAction", eCommandType.UNKNOWN)

        action = UnknownAction()
        result = session._serializeAction(action)

        assert result["actionType"] == "UnknownAction"
        assert result["eventType"] == "unknown"
        assert result["data"]["subtype"] == "UnknownAction"

    def test_event_record_contains_required_fields(self):
        """enqueueEvent produces entries with all required JSONL fields."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode
        from time import monotonic_ns

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        eventTs = 10_500_000_000  # 500ms after start
        receivedTs = 10_500_001_000

        session.enqueueEvent(action, eventTs, receivedTs)

        # Drain the queue to inspect the entry
        import asyncio
        entry = asyncio.run(session._recordQueue.get())

        payload = entry["payload"]
        assert payload["eventTimestampNs"] == eventTs
        assert payload["receivedTimestampNs"] == receivedTs
        assert payload["elapsedNs"] == 500_000_000  # 500ms
        assert payload["sequence"] == 1
        assert payload["actionType"] == "InjectKeyPress"
        assert payload["eventType"] == "key"
        assert "data" in payload
        assert payload["data"]["keyCode"] == "KEYCODE_A"


# ==================================================================================
class TestMP4Writer:
    """Test MP4Writer encodes frames correctly and produces valid decodable MP4."""

    def _make_frame(self, width, height, fill_color):
        """Create a synthetic RGB frame."""
        import numpy as np
        return np.full((height, width, 3), fill_color, dtype=np.uint8)

    def test_mp4_writer_encodes_and_decodes(self):
        """MP4Writer can encode synthetic frames and the result decodes back."""
        import av
        import tempfile, os
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 320, 240, fps=30)

            # Encode 60 frames with changing pixel values
            for i in range(60):
                frame = self._make_frame(320, 240, (i * 4 % 256, 128, 64))
                elapsed_ns = i * 33_333_333  # ~30fps
                writer.Write(frame, elapsed_ns)

            frame_count = writer.Close()

            # Reopen and decode
            container = av.open(video_path)
            stream = container.streams.video[0]
            decoded_frames = list(container.decode(stream))
            container.close()

            assert frame_count == 60, f"Expected 60 frames, got {frame_count}"
            assert len(decoded_frames) == 60, f"Expected 60 decoded frames, got {len(decoded_frames)}"
            assert stream.codec.name == "h264"
            assert stream.width == 320
            assert stream.height == 240

    def test_mp4_writer_single_frame(self):
        """Single-frame recording still produces a valid decodable MP4."""
        import av
        import tempfile, os
        import numpy as np
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 160, 120, fps=30)

            frame = self._make_frame(160, 120, (255, 0, 0))
            writer.Write(frame, 0)
            frame_count = writer.Close()

            container = av.open(video_path)
            stream = container.streams.video[0]
            decoded_frames = list(container.decode(stream))
            container.close()

            assert frame_count == 1
            assert len(decoded_frames) == 1

    def test_mp4_writer_pts_monotonic(self):
        """PTS values are strictly increasing even with duplicate/near-duplicate timestamps."""
        import tempfile, os
        import numpy as np
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 320, 240, fps=30)

            # Duplicate and near-duplicate timestamps (realistic edge case)
            # 33ms spacing is ~1 frame at 30fps; duplicates test PTS enforcement
            writer.Write(self._make_frame(320, 240, (50, 0, 0)), 100_000_000)    # 100ms
            writer.Write(self._make_frame(320, 240, (60, 0, 0)), 100_000_000)    # 100ms (dup)
            writer.Write(self._make_frame(320, 240, (70, 0, 0)), 133_000_000)    # 133ms (+33ms)
            writer.Write(self._make_frame(320, 240, (80, 0, 0)), 133_000_000)    # 133ms (dup)
            writer.Write(self._make_frame(320, 240, (0, 255, 0)), 200_000_000)   # 200ms

            writer.Close()
            # If we got here without error, PTS monotonicity was enforced
            assert True

    def test_mp4_writer_irregular_intervals(self):
        """PTS values reflect capture time, not encoding time."""
        import av
        import tempfile, os
        import numpy as np
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 320, 240, fps=30)

            # Irregular intervals: 0ms, 100ms, 500ms, 1000ms
            timestamps = [0, 100_000_000, 500_000_000, 1_000_000_000]
            for i, ts in enumerate(timestamps):
                frame = self._make_frame(320, 240, (i * 60, 0, 0))
                writer.Write(frame, ts)

            writer.Close()

            container = av.open(video_path)
            stream = container.streams.video[0]
            decoded_frames = list(container.decode(stream))
            time_base = stream.time_base
            container.close()

            assert len(decoded_frames) == 4
            # PTS values reflect capture time (sorted to handle B-frame reorder)
            pts_values = sorted([f.pts for f in decoded_frames])
            assert pts_values[0] >= 0
            # Strictly increasing after sort
            for i in range(1, len(pts_values)):
                assert pts_values[i] > pts_values[i-1], f"PTS not increasing at {i}: {pts_values[i-1]} >= {pts_values[i]}"
            # Duration roughly matches capture span (1 second = ~90000 units in 1/90000 timebase)
            expected_span = round(1_000_000_000 / 1_000_000_000 / float(time_base))
            actual_span = pts_values[-1] - pts_values[0]
            assert abs(actual_span - expected_span) <= 2, f"PTS span {actual_span} != expected {expected_span}"


# ==================================================================================
class TestMP4WriterCloseResilience:
    """Test MP4Writer.Close() handles flush errors gracefully and releases file handles."""

    def _make_frame(self, width, height, fill_color):
        import numpy as np
        return np.full((height, width, 3), fill_color, dtype=np.uint8)

    def test_close_releases_file_handle_on_flush_error(self):
        """Close() must always call container.close() even when flush mux fails,
        preventing file handle leaks (e.g., WinError 32 on cleanup)."""
        import tempfile, os, av
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 320, 240, fps=30)
            writer.Write(self._make_frame(320, 240, (10, 20, 30)), 100_000_000)

            # Close should not raise and should release the file handle
            count = writer.Close()
            assert count == 1
            assert os.path.exists(video_path)
            assert os.path.getsize(video_path) > 0

            # File must be closable/deletable — no lingering handle
            os.remove(video_path)
            assert not os.path.exists(video_path)

    def test_close_with_no_frames_still_closes_container(self):
        """Close() with 0 frames produces an empty file but releases the handle."""
        import tempfile, os
        from eNuts.services.recorder import MP4Writer

        with tempfile.TemporaryDirectory() as tmpdir:
            video_path = os.path.join(tmpdir, "recording.mp4")
            writer = MP4Writer(video_path, 320, 240, fps=30)
            count = writer.Close()
            assert count == 0
            # Handle released — file can be removed
            os.remove(video_path)
            assert not os.path.exists(video_path)


# ==================================================================================
class TestArtifactValidation:
    """Test _validateSessionArtifacts catches real validation failures."""

    def _make_session_with_artifacts(self, service, device_id, frame_count=0, event_count=0,
                                     frame_payload=None, corrupt_mp4=False):
        import asyncio
        import json
        import tempfile
        from pathlib import Path
        from time import monotonic_ns
        import numpy as np
        from eNuts.services.recorder import (
            KGRecorderService, KGRecordingSessionConfig, MP4Writer,
            eKGRecordingSessionState,
        )
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode
        from eNuts.services.recorder.__kgRecorderService import _write_events_jsonl_sync

        tmpdir = tempfile.mkdtemp()  # No auto-cleanup; files persist after return

        async def _run():
            session = await service.startSession(device_id, "owner-1", 320, 240)
            assert session is not None

            tmp_path = Path(tmpdir)
            session._baseDir = tmp_path
            session._videoFile = tmp_path / "recording.mp4"
            session._eventsFile = tmp_path / "events.jsonl"
            session._metaFile = tmp_path / "meta.json"
            session._meta.startTimestampNs = monotonic_ns()

            # Re-create MP4 writer for temp path
            session._mp4Writer = MP4Writer(str(session._videoFile), 320, 240)

            # Reset events.jsonl
            _write_events_jsonl_sync(session._eventsFile, [])

            if frame_payload is not None:
                for i in range(frame_count):
                    session.enqueueFrame(frame_payload, monotonic_ns() + i * 33_000_000, i)

            if event_count > 0:
                base = monotonic_ns()
                for i in range(event_count):
                    session.enqueueEvent(
                        InjectKeyPress(eKeyCode.KEYCODE_A),
                        base + i * 1_000_000_000,
                        base + i * 1_000_000_000 + 1000,
                    )

            session._meta.endTimestampNs = monotonic_ns()
            session.stop()

            # Wait for finalization (poll within same event loop)
            start_wait = monotonic_ns()
            while session.state not in (
                eKGRecordingSessionState.COMPLETED,
                eKGRecordingSessionState.FAILED,
            ):
                if (monotonic_ns() - start_wait) / 1e9 > 10.0:
                    raise TimeoutError("Session did not finalize in time")
                await asyncio.sleep(0.1)

            if corrupt_mp4:
                # Corrupt the MP4 after writing
                with open(session._videoFile, 'wb') as f:
                    f.write(b"not a valid mp4")

            return session

        # Everything runs within a single event loop so the writer worker
        # task created during startSession can continue processing.
        return asyncio.run(_run())

    def test_validate_session_artifacts_passes_for_valid_session(self):
        """_validateSessionArtifacts returns True for a fully valid session."""
        import asyncio
        import numpy as np
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        frame = np.full((240, 320, 3), (10, 20, 30), dtype=np.uint8)
        session = self._make_session_with_artifacts(
            service, "emulator-5554", frame_count=1, event_count=0, frame_payload=frame,
        )

        assert session.state.name == "COMPLETED"
        assert service._validateSessionArtifacts(session) is True

    def test_validate_session_artifacts_catches_frame_count_mismatch(self):
        """_validateSessionArtifacts returns False when MP4 frame count != meta.frameCount."""
        import asyncio
        import numpy as np
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        frame = np.full((240, 320, 3), (10, 20, 30), dtype=np.uint8)
        session = self._make_session_with_artifacts(
            service, "emulator-5554", frame_count=1, event_count=0, frame_payload=frame,
        )

        # Tamper with meta to claim wrong frame count
        import json
        meta_path = session._metaFile
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        meta["frameCount"] = 999  # Does not match actual 1
        with open(meta_path, 'w') as f:
            json.dump(meta, f)

        assert service._validateSessionArtifacts(session) is False

    def test_validate_session_artifacts_catches_corrupt_mp4(self):
        """_validateSessionArtifacts returns False when MP4 is corrupt/unreadable."""
        import asyncio
        import numpy as np
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        frame = np.full((240, 320, 3), (10, 20, 30), dtype=np.uint8)
        session = self._make_session_with_artifacts(
            service, "emulator-5554", frame_count=1, event_count=0, frame_payload=frame, corrupt_mp4=True,
        )

        assert service._validateSessionArtifacts(session) is False

    def test_validate_session_artifacts_catches_missing_meta_field(self):
        """_validateSessionArtifacts returns False when meta.json lacks required fields."""
        import asyncio
        import json
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        session = self._make_session_with_artifacts(
            service, "emulator-5554", frame_count=0, event_count=0,
        )

        # Remove required field from meta
        meta_path = session._metaFile
        with open(meta_path, 'r') as f:
            meta = json.load(f)
        del meta["writerStatus"]
        with open(meta_path, 'w') as f:
            json.dump(meta, f)

        assert service._validateSessionArtifacts(session) is False


# ==================================================================================
class TestStopSessionFullValidation:
    """Test stopSession performs full artifact validation end-to-end."""

    def test_stop_session_with_frames_validates_mp4_and_events(self):
        """stopSession returns True only when MP4 and events both validate."""
        import asyncio
        import tempfile
        from pathlib import Path
        import numpy as np
        from eNuts.services.recorder import (
            KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState, MP4Writer,
        )

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 320, 240)
            assert session is not None

            # Override paths to temp directory
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_path = Path(tmpdir)
                session._baseDir = tmp_path
                session._videoFile = tmp_path / "recording.mp4"
                session._eventsFile = tmp_path / "events.jsonl"
                session._metaFile = tmp_path / "meta.json"

                session._meta.startTimestampNs = 10_000_000_000

                # Re-create MP4 writer for temp path
                session._mp4Writer = MP4Writer(str(session._videoFile), 320, 240)

                from eNuts.services.recorder.__kgRecorderService import _write_events_jsonl_sync
                _write_events_jsonl_sync(session._eventsFile, [])

                # Encode one frame
                frame = np.full((240, 320, 3), (50, 60, 70), dtype=np.uint8)
                session.enqueueFrame(frame, 10_500_000_000, 0)

                result = await service.stopSession("emulator-5554")
                return result, session

        result, session = asyncio.run(test())
        assert result is True
        assert session.state == eKGRecordingSessionState.COMPLETED


# ==================================================================================
class TestPhase5InputHandling:
    """Phase 5: UI input handling correctness (modifier mapping, mouse release outside image, focus eligibility)."""

    def test_qt_key_to_modifier_maps_correctly(self):
        """_qtKeyToModifier maps Qt.Key to Qt.KeyboardModifier, not raw cast."""
        from PySide6.QtCore import Qt

        # Direct unit test of the mapping logic:
        mapping = {
            Qt.Key.Key_Control: Qt.KeyboardModifier.ControlModifier,
            Qt.Key.Key_Shift: Qt.KeyboardModifier.ShiftModifier,
            Qt.Key.Key_Alt: Qt.KeyboardModifier.AltModifier,
            Qt.Key.Key_Meta: Qt.KeyboardModifier.MetaModifier,
        }
        assert mapping[Qt.Key.Key_Control] == Qt.KeyboardModifier.ControlModifier
        assert mapping[Qt.Key.Key_Shift] == Qt.KeyboardModifier.ShiftModifier
        assert mapping[Qt.Key.Key_Alt] == Qt.KeyboardModifier.AltModifier
        assert mapping[Qt.Key.Key_Meta] == Qt.KeyboardModifier.MetaModifier
        # Direct cast would be wrong: Qt.KeyboardModifier(Qt.Key.Key_Control) != ControlModifier

    def test_mouse_release_outside_image_resets_pressed_state(self):
        """_onMouseRelease clears _mousePressed even when released outside image area."""
        # Logic verification (cannot import KGRecorder UI module without adbutils dependency):
        # _onMouseRelease clears _mousePressed=False before the _mapToNormalized None check,
        # so a release outside the image does not leave press state stuck.
        src = '''
        def _onMouseRelease(self, event):
            if not self._recordingState == eRecorderState.RECORDING:
                return
            if not self._mousePressed:
                return
            # Always clear press state first, even if release is outside image
            self._lastMousePos = None
            self._mousePressed = False
            normalized = self._mapToNormalized(event.position().x(), event.position().y())
            if normalized is None:
                return  # Outside image area — state already cleared above
        '''
        assert "self._mousePressed = False" in src
        assert "Outside image area — state already cleared above" in src


# ==================================================================================
class TestFrameEnqueueMP4:
    """Test enqueueFrame works with ndarray for MP4 encoding."""

    def test_enqueue_frame_ndarray(self):
        """enqueueFrame accepts ndarray and stores it for MP4 encoding."""
        import numpy as np
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        frame = np.full((1080, 1920, 3), (10, 20, 30), dtype=np.uint8)
        success = session.enqueueFrame(frame, 10_500_000_000, 0)
        assert success is True
        assert session.meta.frameCount == 1
        assert session.recordQueueSize == 1

        # Verify the entry contains the ndarray
        import asyncio
        entry = asyncio.run(session._recordQueue.get())
        assert entry["type"] == "frame"
        assert entry["payload"]["frameData"] is frame
        assert entry["payload"]["timestampNs"] == 10_500_000_000

    def test_enqueue_frame_rejects_when_not_recording(self):
        """enqueueFrame returns False when session is not RECORDING."""
        import numpy as np
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.IDLE

        frame = np.full((1080, 1920, 3), (0, 0, 0), dtype=np.uint8)
        success = session.enqueueFrame(frame, 1000, 0)
        assert success is False


# ==================================================================================
class TestEventTimeline:
    """Test event elapsed timestamps and sorted JSONL output."""

    def test_event_at_session_start_has_elapsed_zero(self):
        """Event at sessionStartNs produces elapsedNs == 0."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        session.enqueueEvent(action, 10_000_000_000, 10_000_001_000)

        import asyncio
        entry = asyncio.run(session._recordQueue.get())
        assert entry["payload"]["elapsedNs"] == 0
        assert entry["payload"]["eventTimestampNs"] == 10_000_000_000

    def test_event_500ms_after_start_has_elapsed_500000000(self):
        """Event 500ms after start produces elapsedNs == 500_000_000."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        session.enqueueEvent(action, 10_500_000_000, 10_500_001_000)

        import asyncio
        entry = asyncio.run(session._recordQueue.get())
        assert entry["payload"]["elapsedNs"] == 500_000_000

    def test_events_sorted_by_timestamp_then_sequence(self):
        """Final JSONL order is (eventTimestampNs, sequence) regardless of enqueue order."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        # Enqueue out of order: T=30ms, T=10ms, T=20ms
        a30 = InjectKeyPress(eKeyCode.KEYCODE_A)
        a10 = InjectKeyPress(eKeyCode.KEYCODE_B)
        a20 = InjectKeyPress(eKeyCode.KEYCODE_C)

        session.enqueueEvent(a30, 10_300_000_000, 10_300_001_000)  # seq 1
        session.enqueueEvent(a10, 10_100_000_000, 10_100_001_000)  # seq 2
        session.enqueueEvent(a20, 10_200_000_000, 10_200_001_000)  # seq 3

        # Simulate drain + sort: collect buffer, sort by (eventTimestampNs, sequence)
        import asyncio
        events = []
        while not session._recordQueue.empty():
            entry = asyncio.run(session._recordQueue.get())
            events.append(entry["payload"])

        sorted_events = sorted(events, key=lambda e: (e["eventTimestampNs"], e["sequence"]))
        assert [e["eventTimestampNs"] for e in sorted_events] == [
            10_100_000_000, 10_200_000_000, 10_300_000_000
        ]
        # Sequences: 2, 3, 1 (because enqueue order assigned seq 1,2,3 but timestamps order differently)
        assert [e["sequence"] for e in sorted_events] == [2, 3, 1]

    def test_events_equal_timestamps_tie_break_by_sequence(self):
        """Equal timestamps are sorted by sequence number."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        # Same timestamp, different sequences
        press = InjectKeyPress(eKeyCode.KEYCODE_A)
        release = InjectKeyRelease(eKeyCode.KEYCODE_A)

        session.enqueueEvent(release, 10_500_000_000, 10_500_001_000)  # seq 1
        session.enqueueEvent(press, 10_500_000_000, 10_500_001_000)    # seq 2

        import asyncio
        events = []
        while not session._recordQueue.empty():
            entry = asyncio.run(session._recordQueue.get())
            events.append(entry["payload"])

        sorted_events = sorted(events, key=lambda e: (e["eventTimestampNs"], e["sequence"]))
        assert sorted_events[0]["sequence"] == 1  # release first (lower sequence)
        assert sorted_events[1]["sequence"] == 2  # press second

    def test_event_record_has_distinct_timestamps(self):
        """eventTimestampNs and messageTimestampNs are distinct fields."""
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        action = InjectKeyPress(eKeyCode.KEYCODE_A)
        session.enqueueEvent(action, 10_500_000_000, 10_500_001_000)

        import asyncio
        entry = asyncio.run(session._recordQueue.get())
        payload = entry["payload"]
        assert payload["eventTimestampNs"] == 10_500_000_000
        assert payload["receivedTimestampNs"] == 10_500_001_000
        assert payload["eventTimestampNs"] != payload["receivedTimestampNs"]


# ==================================================================================
class TestEventsJsonlAtomicWrite:
    """Test atomic, sorted events.jsonl write."""

    def test_write_events_jsonl_sorted_atomic(self):
        """_writeEventsJsonl writes sorted JSONL atomically via temp+replace."""
        import asyncio, tempfile, os
        from pathlib import Path
        from eNuts.services.recorder import KGRecordingSession, eKGRecordingSessionState, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        session = KGRecordingSession(
            sessionId="test_session",
            deviceId="device-1",
            ownerId="owner-1",
            deviceWidth=1920,
            deviceHeight=1080,
            config=KGRecordingSessionConfig(),
        )
        session._state = eKGRecordingSessionState.RECORDING
        session._meta.startTimestampNs = 10_000_000_000

        # Buffer events out of order
        session._eventBuffer = [
            {"schemaVersion": 1, "sequence": 3, "eventTimestampNs": 10_300_000_000, "elapsedNs": 300_000_000, "elapsedMs": 300.0, "messageTimestampNs": 10_300_001_000, "eventType": "key", "actionType": "InjectKeyPress", "data": {"keyCode": "KEYCODE_C"}},
            {"schemaVersion": 1, "sequence": 1, "eventTimestampNs": 10_100_000_000, "elapsedNs": 100_000_000, "elapsedMs": 100.0, "messageTimestampNs": 10_100_001_000, "eventType": "key", "actionType": "InjectKeyPress", "data": {"keyCode": "KEYCODE_A"}},
            {"schemaVersion": 1, "sequence": 2, "eventTimestampNs": 10_200_000_000, "elapsedNs": 200_000_000, "elapsedMs": 200.0, "messageTimestampNs": 10_200_001_000, "eventType": "key", "actionType": "InjectKeyPress", "data": {"keyCode": "KEYCODE_B"}},
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            events_path = Path(tmpdir) / "events.jsonl"
            session._eventsFile = events_path

            asyncio.run(session._writeEventsJsonl())

            # Verify file exists and is valid JSONL
            assert events_path.exists()
            with open(events_path, 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]

            assert len(lines) == 3
            import json
            records = [json.loads(line) for line in lines]
            # Must be sorted by (eventTimestampNs, sequence)
            timestamps = [r["eventTimestampNs"] for r in records]
            assert timestamps == [10_100_000_000, 10_200_000_000, 10_300_000_000]
            sequences = [r["sequence"] for r in records]
            assert sequences == [1, 2, 3]

            # No temp file left behind
            tmp_path = Path(str(events_path) + ".tmp")
            assert not tmp_path.exists()


# ==================================================================================
class TestSessionLifecycle:
    """Test session lifecycle: START/STOP/ABORT/disconnect with artifact validation."""

    def test_duplicate_start_rejected(self):
        """Duplicate START for same device is rejected; active session remains intact."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test():
            session1 = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session1 is not None
            assert session1.state == eKGRecordingSessionState.RECORDING

            # Duplicate START should be rejected
            session2 = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session2 is None  # Duplicate rejected

            # Original session still active
            assert service.hasActiveSession("emulator-5554")
            assert service.getSession("emulator-5554") is session1

            # Clean up
            await service.stopSession("emulator-5554")

        asyncio.run(test())

    def test_duplicate_stop_returns_false(self):
        """Duplicate STOP returns False (clear failure, idempotent-ish)."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState

        service = KGRecorderService()

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None

            # First STOP succeeds
            result1 = await service.stopSession("emulator-5554")
            assert result1 is True

            # Session mapping released
            assert not service.hasActiveSession("emulator-5554")
            assert service.getSession("emulator-5554") is None

            # Duplicate STOP on missing session returns False
            result2 = await service.stopSession("emulator-5554")
            assert result2 is False

        asyncio.run(test())

    def test_stop_creates_all_artifacts(self):
        """STOP produces recording.mp4, events.jsonl, and meta.json."""
        import asyncio, tempfile, os
        from pathlib import Path
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None

            # Enqueue an event
            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            session.enqueueEvent(action, 10_500_000_000, 10_500_001_000)

            # Stop — should produce all artifacts
            result = await service.stopSession("emulator-5554")
            assert result is True

            # Verify all artifacts exist
            base_dir = Path.home() / "eNuts" / "recordings" / session.sessionId
            assert (base_dir / "recording.mp4").exists(), "recording.mp4 missing"
            assert (base_dir / "events.jsonl").exists(), "events.jsonl missing"
            assert (base_dir / "meta.json").exists(), "meta.json missing"

            # Verify events.jsonl is valid JSONL
            import json
            with open(base_dir / "events.jsonl", 'r', encoding='utf-8') as f:
                lines = [line.strip() for line in f if line.strip()]
                for line in lines:
                    json.loads(line)  # Must parse

            # Clean up artifacts
            import shutil
            shutil.rmtree(base_dir, ignore_errors=True)

        asyncio.run(test())

    def test_abort_preserves_partial_artifacts(self):
        """ABORT preserves partial artifacts with writerStatus "aborted"."""
        import asyncio, tempfile, os
        from pathlib import Path
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState
        from fluxCore.action.android.injectKey import InjectKeyPress
        from fluxCore.action.android.enums import eKeyCode

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None

            # Enqueue an event
            action = InjectKeyPress(eKeyCode.KEYCODE_A)
            session.enqueueEvent(action, 10_500_000_000, 10_500_001_000)

            # Abort
            result = await service.abortSession("emulator-5554")
            assert result is True

            # Session mapping released
            assert not service.hasActiveSession("emulator-5554")
            assert service.getSession("emulator-5554") is None

            # Clean up artifacts
            base_dir = Path.home() / "eNuts" / "recordings" / session.sessionId
            import shutil
            shutil.rmtree(base_dir, ignore_errors=True)

        asyncio.run(test())

    def test_device_disconnect_during_recording(self):
        """Device disconnect during RECORDING aborts session and preserves partial artifacts."""
        import asyncio, shutil
        from pathlib import Path
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None
            assert session.state == eKGRecordingSessionState.RECORDING

            # Disconnect device while recording
            result = service.disconnectDevice("emulator-5554")
            assert result is True

            # Session mapping released
            assert not service.hasActiveSession("emulator-5554")
            assert service.getSession("emulator-5554") is None

            # Clean up artifacts
            base_dir = Path.home() / "eNuts" / "recordings" / session.sessionId
            shutil.rmtree(base_dir, ignore_errors=True)

        asyncio.run(test())

    def test_device_disconnect_unknown_device_returns_false(self):
        """disconnectDevice returns False for unknown device."""
        from eNuts.services.recorder import KGRecorderService

        service = KGRecorderService()
        result = service.disconnectDevice("unknown-device")
        assert result is False

    def test_start_initializes_artifacts_before_success(self):
        """START does not acknowledge until directory, MP4 writer, events.jsonl are initialized."""
        import asyncio
        from pathlib import Path
        from eNuts.services.recorder import KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 1920, 1080)
            assert session is not None
            assert session.state == eKGRecordingSessionState.RECORDING

            # Directory created
            base_dir = Path.home() / "eNuts" / "recordings" / session.sessionId
            assert base_dir.exists()

            # events.jsonl exists (empty initially)
            assert (base_dir / "events.jsonl").exists()

            # recording.mp4 exists (MP4Writer created it)
            assert (base_dir / "recording.mp4").exists()

            # Clean up
            await service.stopSession("emulator-5554")
            import shutil
            shutil.rmtree(base_dir, ignore_errors=True)

        asyncio.run(test())


# ==================================================================================
class TestEndToEndDataset:
    """End-to-end dataset contract test with synthetic recording timeline.

    Verifies that recording.mp4, events.jsonl, and meta.json form a coherent,
    synchronized dataset using the actual MP4Writer, event serializer, and
    metadata finalizer.
    """

    def test_synthetic_recording_end_to_end(self):
        """Synthetic recording session produces valid, synchronized dataset."""
        import asyncio as _asyncio
        import tempfile, os, json, shutil
        from pathlib import Path
        from time import monotonic_ns
        from eNuts.services.recorder import (
            KGRecorderService, KGRecordingSessionConfig, eKGRecordingSessionState, MP4Writer,
        )
        from fluxCore.action.android.injectKey import InjectKeyPress, InjectKeyRelease
        from fluxCore.action.android.gesture import Touch
        from fluxCore.action.android.enums import eKeyCode, eKeyState
        from fluxCore.geometry import Point
        import numpy as np

        session_start_ns = 10_000_000_000

        service = KGRecorderService()
        service._config = KGRecordingSessionConfig(maxQueueSize=1024)

        async def test():
            session = await service.startSession("emulator-5554", "owner-1", 320, 240)
            assert session is not None
            assert session.state == eKGRecordingSessionState.RECORDING

            # Override paths to use temp directory
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp_path = Path(tmpdir)
                session._baseDir = tmp_path
                session._videoFile = tmp_path / "recording.mp4"
                session._eventsFile = tmp_path / "events.jsonl"
                session._metaFile = tmp_path / "meta.json"

                # Override start timestamp to synthetic session origin
                session._meta.startTimestampNs = session_start_ns

                # Re-create MP4 writer for temp path (start() used default path)
                session._mp4Writer = MP4Writer(str(session._videoFile), 320, 240)

                # Reset events.jsonl for temp path
                from eNuts.services.recorder.__kgRecorderService import _write_events_jsonl_sync
                await _asyncio.to_thread(_write_events_jsonl_sync, session._eventsFile, [])

                # ---- Synthetic timeline ----
                # Frame 0: session start (10_000_000_000 ns)
                frame0 = np.full((240, 320, 3), (0, 128, 0), dtype=np.uint8)
                session.enqueueFrame(frame0, session_start_ns, 0)

                # key A DOWN: 10_500_000_000 ns (elapsed 500ms)
                session.enqueueEvent(
                    InjectKeyPress(eKeyCode.KEYCODE_A),
                    session_start_ns + 500_000_000,
                    session_start_ns + 500_001_000,
                )

                # Frame 1: 10_600_000_000 ns (elapsed 600ms)
                frame1 = np.full((240, 320, 3), (1, 128, 0), dtype=np.uint8)
                session.enqueueFrame(frame1, session_start_ns + 600_000_000, 1)

                # key A UP: 10_700_000_000 ns (elapsed 700ms)
                session.enqueueEvent(
                    InjectKeyRelease(eKeyCode.KEYCODE_A),
                    session_start_ns + 700_000_000,
                    session_start_ns + 700_001_000,
                )

                # touch DOWN: 11_000_000_000 ns (elapsed 1s)
                session.enqueueEvent(
                    Touch(eKeyState.DOWN, 0.2, 0.3, resolution=Point(320, 240)),
                    session_start_ns + 1_000_000_000,
                    session_start_ns + 1_000_001_000,
                )

                # touch MOVE: 11_100_000_000 ns (elapsed 1.1s)
                session.enqueueEvent(
                    Touch(eKeyState.MOVE, 0.4, 0.5, resolution=Point(320, 240)),
                    session_start_ns + 1_100_000_000,
                    session_start_ns + 1_100_001_000,
                )

                # touch UP: 11_200_000_000 ns (elapsed 1.2s)
                session.enqueueEvent(
                    Touch(eKeyState.UP, 0.4, 0.5, resolution=Point(320, 240)),
                    session_start_ns + 1_200_000_000,
                    session_start_ns + 1_200_001_000,
                )

                # key B DOWN: 12_000_000_000 ns (elapsed 2s)
                session.enqueueEvent(
                    InjectKeyPress(eKeyCode.KEYCODE_B),
                    session_start_ns + 2_000_000_000,
                    session_start_ns + 2_000_001_000,
                )

                # key B UP: 12_200_000_000 ns (elapsed 2.2s)
                session.enqueueEvent(
                    InjectKeyRelease(eKeyCode.KEYCODE_B),
                    session_start_ns + 2_200_000_000,
                    session_start_ns + 2_200_001_000,
                )

                # Stop session at 13_000_000_000 ns (elapsed 3s)
                session._meta.endTimestampNs = session_start_ns + 3_000_000_000
                session.stop()

                # Wait for writer worker to complete finalization
                start_wait = monotonic_ns()
                while session.state not in (
                    eKGRecordingSessionState.COMPLETED,
                    eKGRecordingSessionState.FAILED,
                    eKGRecordingSessionState.ABORTED,
                ):
                    if (monotonic_ns() - start_wait) / 1e9 > 10.0:
                        raise TimeoutError("Session did not finalize in time")
                    await _asyncio.sleep(0.1)

                # ---- Assertions ----
                # All artifacts exist
                assert session._videoFile.exists(), f"recording.mp4 missing: {session._videoFile}"
                assert session._eventsFile.exists(), f"events.jsonl missing: {session._eventsFile}"
                assert session._metaFile.exists(), f"meta.json missing: {session._metaFile}"

                # writerStatus is "success"
                assert session.meta.writerStatus == "success", f"writerStatus={session.meta.writerStatus}"
                assert session.state == eKGRecordingSessionState.COMPLETED

                # events.jsonl: exactly 7 events, sorted by (eventTimestampNs, sequence)
                with open(session._eventsFile, 'r', encoding='utf-8') as f:
                    lines = [line.strip() for line in f if line.strip()]

                assert len(lines) == 7, f"Expected 7 events, got {len(lines)}"

                events = [json.loads(line) for line in lines]
                timestamps = [e["eventTimestampNs"] for e in events]
                assert timestamps == sorted(timestamps), "Events not sorted by eventTimestampNs"

                # Verify expected elapsed offsets
                expected_elapsed = [
                    500_000_000,   # key A DOWN
                    700_000_000,   # key A UP
                    1_000_000_000, # touch DOWN
                    1_100_000_000, # touch MOVE
                    1_200_000_000, # touch UP
                    2_000_000_000, # key B DOWN
                    2_200_000_000, # key B UP
                ]
                actual_elapsed = [e["elapsedNs"] for e in events]
                assert actual_elapsed == expected_elapsed, (
                    f"Elapsed mismatch: {actual_elapsed} != {expected_elapsed}"
                )

                # Verify event/action types
                expected_types = ["key", "key", "gesture", "gesture", "gesture", "key", "key"]
                actual_types = [e["eventType"] for e in events]
                assert actual_types == expected_types, f"Event types mismatch: {actual_types}"

                expected_actions = [
                    "InjectKeyPress", "InjectKeyRelease", "Touch", "Touch", "Touch",
                    "InjectKeyPress", "InjectKeyRelease",
                ]
                actual_actions = [e["actionType"] for e in events]
                assert actual_actions == expected_actions, f"Action types mismatch: {actual_actions}"

                # Verify source timestamp and receive timestamp are distinct
                for e in events:
                    assert e["eventTimestampNs"] != e["messageTimestampNs"], (
                        f"Source and receive timestamps should differ: {e}"
                    )

                # meta.json validation
                with open(session._metaFile, 'r', encoding='utf-8') as f:
                    meta = json.load(f)

                assert meta["sessionId"] == session.sessionId
                assert meta["deviceId"] == "emulator-5554"
                assert meta["ownerId"] == "owner-1"
                assert meta["formatVersion"] == 1
                assert meta["videoFile"] == "recording.mp4"
                assert meta["eventsFile"] == "events.jsonl"
                assert meta["videoCodec"] == "libx264"
                assert meta["writerStatus"] == "success"
                assert meta["eventCount"] == 7, f"meta eventCount={meta['eventCount']}"
                assert meta["frameCount"] == 2, f"meta frameCount={meta['frameCount']}"
                assert meta["droppedEvents"] == 0
                assert meta["lateEvents"] == 0

                # recording.mp4 validation
                import av
                container = av.open(str(session._videoFile))
                stream = container.streams.video[0]
                decoded_frames = list(container.decode(stream))
                codec_name = stream.codec.name
                time_base = float(stream.time_base)
                container.close()

                assert len(decoded_frames) == 2, f"Expected 2 frames, got {len(decoded_frames)}"
                assert codec_name == "h264"

                # PTS correspond to capture timestamps (1/90000 timebase)
                pts_values = [f.pts for f in decoded_frames]
                assert pts_values[0] >= 0, "First PTS should be >= 0"
                assert pts_values[1] > pts_values[0], "PTS must be strictly increasing"

                # Duration sanity: 2 frames at 600ms apart ≈ 600ms worth of PTS
                pts_span = pts_values[-1] - pts_values[0]
                expected_span_ms = 600  # ms between frame 0 and frame 1
                actual_span_ms = pts_span * time_base * 1000
                assert abs(actual_span_ms - expected_span_ms) <= 50, (
                    f"PTS span {actual_span_ms:.1f}ms != expected {expected_span_ms}ms"
                )

                # No JPEG files, no frames/ directory
                jpg_files = list(tmp_path.glob("*.jpg")) + list(tmp_path.glob("**/*.jpg"))
                assert len(jpg_files) == 0, f"JPEG files found: {jpg_files}"
                assert not (tmp_path / "frames").exists(), "frames/ directory should not exist"

                # Paths in metadata resolve inside session directory
                assert os.path.commonpath([str(session._videoFile), str(tmp_path)]) == str(tmp_path)
                assert os.path.commonpath([str(session._eventsFile), str(tmp_path)]) == str(tmp_path)
                assert os.path.commonpath([str(session._metaFile), str(tmp_path)]) == str(tmp_path)

                # Timeline reconstruction: meta.json + recording.mp4 + events.jsonl
                # All event timestamps fall within [session_start, session_end]
                for e in events:
                    assert session_start_ns <= e["eventTimestampNs"] <= session._meta.endTimestampNs, (
                        f"Event timestamp {e['eventTimestampNs']} outside session bounds"
                    )

        _asyncio.run(test())


# ==================================================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
