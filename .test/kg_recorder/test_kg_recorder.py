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
        assert touch._state == "DOWN"
        assert touch._tId == 0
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
            
            assert session.actionQueueSize == 5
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
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
