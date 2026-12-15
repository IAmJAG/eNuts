# ==================================================================================
from __future__ import annotations

from typing import Any, Protocol

from .__objectClassification import iObjectClassification
from .__objectDetection import iObjectDetection
from .__objectTaxonomy import iObjectTaxonomy


# ==================================================================================
class iObjectClassifier(Protocol):
    def classify(
        self, frame: Any, detection: iObjectDetection, taxonomy: iObjectTaxonomy
    ) -> iObjectClassification | None: ...
