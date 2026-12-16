# ==================================================================================
# src/fluxCore/actions/androidAction/touch/__touch.py
# ==================================================================================
from struct import pack

from ....geometry import Point
from ....types.interface.geometry import iPoint

# ==================================================================================
from ....types.interface.sockets import iControlSocket
from ..__androidAction import AndroidAction as Action
from ..__const import (
    DEFAULT_FINGER_ID,
    PRESSURE_MAX,
    PRESSURE_MIN,
    PRIMARY_BUTTON,
)
from ..enums import (
    eCommandType,
    eKeyState,
)


class Touch(Action):
    """Touch action with normalized coordinates (0.0-1.0).

    Normalized coordinates are the canonical stored representation.
    Device pixel conversion happens at execution time using current device resolution.
    """
    def __init__(
        self,
        state: eKeyState,
        x: float,
        y: float,
        resolution: iPoint = Point(0, 0),
        tId: int = DEFAULT_FINGER_ID,
        *args,
        **kwargs,
    ):
        super().__init__(None, eCommandType.INJECT_TOUCH_EVENT, *args, **kwargs)
        
        # Store normalized coordinates as canonical values
        # x, y should be in [0.0, 1.0] range
        if not (0.0 <= x <= 1.0) or not (0.0 <= y <= 1.0):
            raise ValueError(f"Normalized coordinates must be in [0.0, 1.0], got x={x}, y={y}")
        
        self._xNorm: float = float(x)
        self._yNorm: float = float(y)
        self._state = state
        self._tId = tId
        
        # Store device resolution at creation time for reference
        self._creationWidth = int(resolution.x) if resolution.x > 0 else 0
        self._creationHeight = int(resolution.y) if resolution.y > 0 else 0
        
        self.name = f"{self.name}_{state.name}_ID_{tId}_{self._xNorm:.4f}x{self._yNorm:.4f}".upper()
        self.Properties.extend(["_xNorm", "_yNorm", "_state", "_tId", "_creationWidth", "_creationHeight"])

    def _toDevicePixels(self, width: int, height: int) -> tuple[int, int]:
        """Convert normalized coordinates to device pixels for current resolution."""
        x = int(round(self._xNorm * width))
        y = int(round(self._yNorm * height))
        # Clamp to valid range
        x = max(0, min(x, width - 1)) if width > 0 else 0
        y = max(0, min(y, height - 1)) if height > 0 else 0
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
            raise RuntimeError(f"Cannot execute Touch: device resolution unknown (creation: {width}x{height})")
        
        x, y = self._toDevicePixels(width, height)
        
        action = self._state.value
        pressure = PRESSURE_MIN if self._state.value == 1 else PRESSURE_MAX
        
        # Pack with current device dimensions
        self._pkg: bytes = pack(">BqiiHHHii", action, self._tId, x, y, width, height, pressure, PRIMARY_BUTTON, 1)
        
        try:            
            await super().execute(control, self._pkg)
        except Exception as ex:
            raise ex
