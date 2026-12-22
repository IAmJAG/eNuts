# ==================================================================================
# Runtime detection and operational settings for GameObjectPolicy.
#
# Settings are changeable between inference calls without model reload or
# retraining. All values are validated on construction and on mutation.
# ==================================================================================
from __future__ import annotations

# ==================================================================================
from dataclasses import dataclass
from typing import Literal

# ==================================================================================
from .__exceptions import GameObjectPolicyError

# ==================================================================================
RetentionMode = Literal["ALL", "TOP_K"]
# ==================================================================================

# ==================================================================================
class GameObjectConfigError(GameObjectPolicyError):
    """Raised when a runtime configuration value is invalid."""

# ==================================================================================
@dataclass(frozen=True)
class GameObjectRuntimeConfig:
    """Immutable runtime detection settings.

    Attributes:
        candidateConfidenceThreshold: minimum confidence for an individual
            class prediction to qualify (inclusive, [0, 1]).
        iouThreshold: NMS overlap threshold [0, 1].
        maxDetections: maximum detection records returned per frame (>= 1).
        retentionMode: "ALL" retains all qualifying predictions; "TOP_K"
            retains at most K.
        retentionK: positive integer, required only when mode is "TOP_K";
            ignored when mode is "ALL".
        operationalFailureThreshold: number of consecutive operational
            inference failures tolerated before halting (>= 0).
    """

    candidateConfidenceThreshold: float = 0.25
    iouThreshold: float = 0.45
    maxDetections: int = 100
    retentionMode: RetentionMode = "ALL"
    retentionK: int = 1
    operationalFailureThreshold: int = 3

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        errors: list[str] = []

        threshold = self.candidateConfidenceThreshold
        if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
            errors.append(
                "candidateConfidenceThreshold must be a real number"
            )
        elif not 0.0 <= threshold <= 1.0:
            errors.append(
                "candidateConfidenceThreshold must be in [0, 1]"
            )

        iou = self.iouThreshold
        if not isinstance(iou, (int, float)) or isinstance(iou, bool):
            errors.append("iouThreshold must be a real number")
        elif not 0.0 <= iou <= 1.0:
            errors.append("iouThreshold must be in [0, 1]")

        maxDet = self.maxDetections
        if not isinstance(maxDet, int) or isinstance(maxDet, bool):
            errors.append("maxDetections must be an integer")
        elif maxDet < 1:
            errors.append("maxDetections must be >= 1")

        mode = self.retentionMode
        if mode not in ("ALL", "TOP_K"):
            errors.append('retentionMode must be "ALL" or "TOP_K"')

        k = self.retentionK
        if not isinstance(k, int) or isinstance(k, bool):
            errors.append("retentionK must be an integer")
        elif mode == "TOP_K" and k < 1:
            errors.append("retentionK must be >= 1 when retentionMode is TOP_K")

        thr = self.operationalFailureThreshold
        if not isinstance(thr, int) or isinstance(thr, bool):
            errors.append("operationalFailureThreshold must be an integer")
        elif thr < 0:
            errors.append("operationalFailureThreshold must be >= 0")

        if errors:
            raise GameObjectConfigError("; ".join(errors))

    def withChanges(self, **kwargs) -> "GameObjectRuntimeConfig":
        """Return a new config with the given fields replaced and validated."""
        fields = {
            "candidateConfidenceThreshold": self.candidateConfidenceThreshold,
            "iouThreshold": self.iouThreshold,
            "maxDetections": self.maxDetections,
            "retentionMode": self.retentionMode,
            "retentionK": self.retentionK,
            "operationalFailureThreshold": self.operationalFailureThreshold,
        }
        fields.update(kwargs)
        return GameObjectRuntimeConfig(**fields)
