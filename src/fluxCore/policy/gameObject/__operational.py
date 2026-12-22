# ==================================================================================
# Operational failure tracking, warning reporting, and threshold halt behavior.
#
# Invalid caller input is an input error and is NOT counted as an operational
# inference failure. Operational failures increment a counter; successful
# inference decrements it (never below zero). Reaching the configured threshold
# halts inference and raises a threshold exception preserving the triggering
# exception as its cause.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from jAGFx.logging import warning

# ==================================================================================
from .__exceptions import (
    GameObjectHaltedError,
    GameObjectInferenceError,
)


# ==================================================================================
class OperationalTracker:
    """Tracks operational inference failures and enforces the halt threshold."""

    def __init__(self, threshold: int) -> None:
        if not isinstance(threshold, int) or isinstance(threshold, bool):
            raise ValueError("operationalFailureThreshold must be an integer")
        if threshold < 0:
            raise ValueError("operationalFailureThreshold must be >= 0")
        self._threshold = threshold
        self._failureCount = 0
        self._halted = False

    @property
    def failureCount(self) -> int:
        return self._failureCount

    @property
    def threshold(self) -> int:
        return self._threshold

    @property
    def isHalted(self) -> bool:
        return self._halted

    def recordSuccess(self) -> None:
        """A successful inference decrements the counter, never below zero."""
        if self._failureCount > 0:
            self._failureCount -= 1
        # A success does not un-halt; once halted, the policy stays halted.
        # (Callers should create a fresh policy or reset explicitly.)

    def recordFailure(self, exception: Exception) -> None:
        """Record an operational inference failure.

        Increments the counter, emits a warning, and raises HaltedError if the
        threshold is reached (the failure that reaches the threshold is warned
        about before the exception is raised).
        """
        self._failureCount += 1
        warning(
            f"GameObjectPolicy inference failure ({self._failureCount}/"
            f"{self._threshold})",
            err=exception,
        )
        if self._failureCount >= self._threshold:
            self._halted = True
            raise GameObjectHaltedError(
                f"GameObjectPolicy halted after {self._failureCount} "
                f"consecutive operational inference failures (threshold="
                f"{self._threshold})"
            ) from exception

    def checkHalted(self) -> None:
        """Raise HaltedError if the policy is halted, without invoking the model."""
        if self._halted:
            raise GameObjectHaltedError(
                "GameObjectPolicy is halted; inference calls are rejected "
                "until the policy is reset."
            )

    def wrapInferenceFailure(self, exception: Exception) -> GameObjectInferenceError:
        """Wrap an operational inference exception preserving its cause."""
        return GameObjectInferenceError(
            f"GameObjectPolicy inference failed: {exception}"
        )

    def reset(self) -> None:
        """Reset the tracker (failure count and halt state) for reuse."""
        self._failureCount = 0
        self._halted = False
