# ==================================================================================
# src/fluxCore/actions/androidAction/touch/__tap.py
# ==================================================================================
import math
import random

# ==================================================================================
from struct import pack

# ==================================================================================
from ....geometry import Point
from ....types.interface.geometry import iPoint
from ....types.interface.sockets import iControlSocket
from ..__androidAction import AndroidAction as Action
from ..__const import (
    DEFAULT_FINGER_ID,
    PRESSURE_MAX,
    PRESSURE_MIN,
    PRIMARY_BUTTON,
)
from ..enums import eCommandType, eKeyState
from .__touch import Touch


# ==================================================================================
class Tap(Action):
    """Tap action with normalized coordinates (0.0-1.0).

    Normalized coordinates are the canonical stored representation.
    Device pixel conversion happens at execution time using current device resolution.
    Generates DOWN and UP events with slight jitter on release.
    """
    def __init__(
        self,
        x: float, y: float,
        tId: int = DEFAULT_FINGER_ID,
        resolution: iPoint = Point(0, 0),
        rngRadius: int = 5,
        *args,
        **kwargs,
    ):
        super().__init__(None, eCommandType.INJECT_TOUCH_EVENT, *args, **kwargs)        
        
        # Store normalized coordinates as canonical values
        if not (0.0 <= x <= 1.0) or not (0.0 <= y <= 1.0):
            raise ValueError(f"Normalized coordinates must be in [0.0, 1.0], got x={x}, y={y}")
        
        self._xNorm: float = float(x)
        self._yNorm: float = float(y)
        self._tId = tId
        self._rngRadius = rngRadius
        
        # Store device resolution at creation time for reference
        self._creationWidth = int(resolution.x) if resolution.x > 0 else 0
        self._creationHeight = int(resolution.y) if resolution.y > 0 else 0
        
        self.name = f"{self.name}_TAP_ID_{tId}_{self._xNorm:.4f}x{self._yNorm:.4f}".upper()
        self.Properties.extend(["_xNorm", "_yNorm", "_tId", "_rngRadius", "_creationWidth", "_creationHeight"])

    def _toDevicePixels(self, width: int, height: int) -> tuple[int, int]:
        """Convert normalized coordinates to device pixels for current resolution."""
        x = int(round(self._xNorm * width))
        y = int(round(self._yNorm * height))
        # Clamp to valid range
        x = max(0, min(x, width - 1)) if width > 0 else 0
        y = max(0, min(y, height - 1)) if height > 0 else 0
        return x, y

    def _randomPoint(self, radius: int, x: int, y: int) -> tuple[int, int]:
        """Generate a random point within radius of (x, y)."""
        theta = random.uniform(0, 2 * math.pi)
        x = int(x + radius * math.cos(theta))
        y = int(y + radius * math.sin(theta))
        return x, y

    def updateResolution(self, width: int, height: int) -> None:
        """Update the device resolution for execution."""
        self._creationWidth = width
        self._creationHeight = height

    async def execute(self, control: iControlSocket):
        # Device resolution must be available at execution time
        width = self._creationWidth
        height = self._creationHeight
        
        if width <= 0 or height <= 0:
            raise RuntimeError(f"Cannot execute Tap: device resolution unknown (creation: {width}x{height})")
        
        # Press at normalized position
        x0, y0 = self._toDevicePixels(width, height)
        pkgPressed: bytes = pack(">BQIIHHHI", eKeyState.DOWN.value, self._tId, x0, y0, width, height, PRESSURE_MAX, PRIMARY_BUTTON)
        
        # Release with slight jitter
        x1, y1 = self._randomPoint(self._rngRadius, x0, y0)
        x1 = max(0, min(x1, width - 1))
        y1 = max(0, min(y1, height - 1))
        pkgReleased: bytes = pack(">BQIIHHHI", eKeyState.UP.value, self._tId, x1, y1, width, height, PRESSURE_MIN, PRIMARY_BUTTON)
        
        try:
            await Action.execute(self, control, pkgPressed)
            await Action.execute(self, control, pkgReleased)
        except Exception as ex:
            raise ex
