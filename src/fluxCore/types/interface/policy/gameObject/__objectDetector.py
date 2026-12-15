# ==================================================================================
from __future__ import annotations

from typing import Any, Protocol, Sequence

from .__objectDetection import iObjectDetection


# ==================================================================================
class iObjectDetector(Protocol):
    def detectAndTrack(
        self, frame: Any, screenId: str, sessionId: str
    ) -> Sequence[iObjectDetection]: ...
