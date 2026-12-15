# ==================================================================================
from __future__ import annotations

from typing import Any

from .__gameObjectPolicyCore import GameObjectPolicyCore
from .__objectResult import ObjectResult


# ==================================================================================
class GameObjectPolicy:
    def __init__(self, core: GameObjectPolicyCore) -> None:
        self._core = core
        self._lastFrame: dict[tuple[str, str], int] = {}

    def processFrame(
        self,
        frame: Any,
        screenId: str,
        sessionId: str = 'default',
        frameIndex: int | None = None,
    ) -> tuple[ObjectResult, ...]:
        if frame is None:
            raise ValueError('Frame cannot be None.')

        if not screenId or not sessionId:
            raise ValueError('ScreenId and SessionId cannot be empty.')

        self._validateFrame(frame)
        lScope = (screenId, sessionId)
        lNextFrame = frameIndex if frameIndex is not None else (
            self._lastFrame.get(lScope, -1) + 1
        )

        if lNextFrame < 0:
            raise ValueError('FrameIndex cannot be negative.')

        if lNextFrame <= self._lastFrame.get(lScope, -1):
            raise ValueError('FrameIndex must increase within a session.')

        lResults = self._core.processFrame(
            frame, screenId, sessionId, lNextFrame
        )
        self._lastFrame[lScope] = lNextFrame
        return lResults

    def getRecords(
        self, screenId: str, sessionId: str = 'default',
        includeInvisible: bool = True
    ) -> tuple[ObjectResult, ...]:
        return self._core.getRecords(
            screenId, sessionId, includeInvisible
        )

    def resetSession(
        self, screenId: str, sessionId: str = 'default'
    ) -> None:
        self._core.resetSession(screenId, sessionId)
        self._lastFrame.pop((screenId, sessionId), None)

    def _validateFrame(self, frame: Any) -> None:
        lShape = getattr(frame, 'shape', None)

        if lShape is not None:
            if len(lShape) < 2 or lShape[0] <= 0 or lShape[1] <= 0:
                raise ValueError('Frame has invalid dimensions.')
            return

        lSize = getattr(frame, 'size', None)
        if lSize is not None and isinstance(lSize, tuple):
            if len(lSize) < 2 or lSize[0] <= 0 or lSize[1] <= 0:
                raise ValueError('Frame has invalid dimensions.')
            return

        raise TypeError('Frame must expose a valid shape or size.')
