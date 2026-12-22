# ==================================================================================
# Custom exceptions for the game-object detection policy.
# ==================================================================================
from __future__ import annotations


# ==================================================================================
class GameObjectPolicyError(Exception):
    """Base exception for all game-object policy errors."""

# ==================================================================================
class GameObjectInputError(GameObjectPolicyError):
    """Raised for invalid caller input (rank, channels, dtype, range, device).

    Input errors are NOT operational inference failures and must not be
    counted by the operational failure counter or reported through the
    operational warning/recovery mechanism.
    """

# ==================================================================================
class GameObjectInferenceError(GameObjectPolicyError):
    """Raised for operational inference failures.

    Wraps the underlying detector/model exception as __cause__ so the chain
    is preserved for diagnostics.
    """

# ==================================================================================
class GameObjectHaltedError(GameObjectPolicyError):
    """Raised when the policy has halted due to reaching the operational
    failure threshold.

    The triggering inference exception is preserved as __cause__.
    Subsequent inference calls fail immediately without invoking the model.
    """
