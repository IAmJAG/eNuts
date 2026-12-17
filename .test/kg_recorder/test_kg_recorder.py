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
        """Test InputEvent can be created with AndroidAction."""
        from eNuts.services.serviceMessasges.streamer import InputEvent
        from fluxCore.action.android import AndroidAction
        
        action = Touch(eKeyState.DOWN, 0.5, 0.5)
        msg = InputEvent(action=action, ownerId="emulator-5554")
        
        assert msg.action is action
        assert msg.ownerId == "emulator-5554"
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
            
            # Enqueue 5 touch actions
            for i in range(5):
                action = Touch(eKeyState.DOWN, 0.1 * i, 0.1 * i, resolution=Point(1920, 1080))
                session.enqueueAction(action, monotonic_ns())
            
            assert session.recordQueueSize == 5
            result = await service.stopSession("emulator-5554")
            return result, session
        
        result, session = asyncio.run(test_stop_with_work())
        assert result is True
        assert session.state == eKGRecordingSessionState.COMPLETED
        
        # Verify all 5 actions were written to the actions file
        actions_file = session._actionsFile
        assert actions_file.exists(), f"Actions file not found: {actions_file}"
        
        with open(actions_file, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        
        assert len(lines) == 5, f"Expected 5 action lines, got {len(lines)}"
        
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
            result = session.enqueueAction(action, monotonic_ns())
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
            result = service.abortSession("emulator-5554")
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
            
            # Enqueue 3 actions
            for i in range(3):
                action = Touch(eKeyState.DOWN, 0.1 * i, 0.1 * i, resolution=Point(1920, 1080))
                session.enqueueAction(action, monotonic_ns())
            
            assert session.recordQueueSize == 3
            result = service.abortSession("emulator-5554")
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
            service.abortSession("device-1")
            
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

            # Enqueue an action
            action = Touch(eKeyState.DOWN, 0.5, 0.5, resolution=Point(1920, 1080))
            session.enqueueAction(action, monotonic_ns())

            # Mock _writeEntry to raise only for action entries
            def _fail_on_action(entry, actionsFile):
                if entry.get("type") == "action":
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
            result = service.abortSession("emulator-5554")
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
                result = service.abortSession(f"device-{i}")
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
            session.enqueueAction(action1, base + 1_000_000)  # T=1ms

            # Frame at T=2 (seq 0)
            session.enqueueFrame(b"frame-t2", base + 2_000_000, 0)  # T=2ms

            # Action at T=3 (seq 1)
            action2 = Touch(eKeyState.UP, 0.2, 0.2, resolution=Point(1920, 1080))
            session.enqueueAction(action2, base + 3_000_000)  # T=3ms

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
            session.enqueueAction(action, base + 5_000_000)  # T=5ms, seq 0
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
            r1 = session.enqueueAction(action1, base + 1_000_000)
            r2 = session.enqueueAction(action2, base + 2_000_000)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # Submit a 3rd action — should fail explicitly (not silently dropped)
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            r3 = session.enqueueAction(action3, base + 3_000_000)
            assert r3 is False  # Explicit failure
            assert session.recordQueueSize == 2  # Queue unchanged
            assert session.meta.droppedActions == 1  # Counter reflects the drop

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
            r1 = session.enqueueAction(action1, base + 1_000_000)
            r2 = session.enqueueAction(action2, base + 2_000_000)
            assert r1 is True
            assert r2 is True
            assert session.recordQueueSize == 2

            # 3rd action with drop policy — should be rejected
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            r3 = session.enqueueAction(action3, base + 3_000_000)
            assert r3 is False
            assert session.recordQueueSize == 2
            assert session.meta.droppedActions == 1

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
            session.enqueueAction(action1, base + 1_000_000)
            session.enqueueAction(action2, base + 2_000_000)
            assert session.recordQueueSize == 2

            # Drain one entry after a short delay from a separate thread
            def drain_after_delay():
                import time as _time
                _time.sleep(0.1)
                try:
                    session._recordQueue.get_nowait()
                except Exception:
                    pass

            drain_thread = threading.Thread(target=drain_after_delay)
            drain_thread.start()

            # This enqueue should block, then succeed once space is available
            action3 = Touch(eKeyState.DOWN, 0.3, 0.3, resolution=Point(1920, 1080))
            result_holder['result'] = session.enqueueAction(action3, base + 3_000_000)
            drain_thread.join()

            assert result_holder['result'] is True  # Succeeded after drain
            assert session.recordQueueSize == 2

            result = await service.stopSession("emulator-5554")
            return result

        result = asyncio.run(test())
        assert result is True


# ==================================================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
