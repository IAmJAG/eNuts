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
        
        encoded = touch.encode()
        assert "_xNorm" in encoded
        assert "_yNorm" in encoded
        assert encoded["_xNorm"] == 0.5
        assert encoded["_yNorm"] == 0.5
        assert encoded["_state"] == "DOWN"
        assert encoded["_tId"] == 0

    def test_tap_serialization(self):
        """Test Tap can be encoded and decoded."""
        tap = Tap(
            x=0.25,
            y=0.75,
            resolution=Point(1920, 1080),
        )
        
        encoded = tap.encode()
        assert "_xNorm" in encoded
        assert "_yNorm" in encoded
        assert encoded["_xNorm"] == 0.25
        assert encoded["_yNorm"] == 0.75

    def test_inject_key_serialization(self):
        """Test InjectKey can be encoded and decoded."""
        key = InjectKey(eKeyCode.HOME)
        
        encoded = key.encode()
        assert "_keyCode" in encoded
        assert encoded["_keyCode"] == "HOME"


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
        from eNuts.services.recorder import KGRecorderService, eKGRecordingSessionState
        
        service = KGRecorderService()
        session = service.startSession("emulator-5554", "owner-1", 1920, 1080)
        
        assert session is not None
        assert session.sessionId.startswith("kgrec_emulator-5554_")
        assert session.deviceId == "emulator-5554"
        assert session.state == eKGRecordingSessionState.RECORDING

    def test_duplicate_session_rejected(self):
        """Test starting session for same device returns None."""
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        service.startSession("emulator-5554", "owner-1", 1920, 1080)
        session2 = service.startSession("emulator-5554", "owner-1", 1920, 1080)
        
        assert session2 is None

    def test_stop_session(self):
        """Test stopping a session."""
        import asyncio
        from eNuts.services.recorder import KGRecorderService
        
        service = KGRecorderService()
        session = service.startSession("emulator-5554", "owner-1", 1920, 1080)
        
        # Stop session (async)
        async def test_stop():
            result = service.stopSession("emulator-5554")
            return result
        
        result = asyncio.run(test_stop())
        assert result is True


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
