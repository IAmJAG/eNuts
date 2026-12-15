# ==================================================================================
from __future__ import annotations

from typing import Any

from .__iObjectClassifier import iObjectClassifier
from .__iObjectDetector import iObjectDetector
from .__objectClassification import ObjectClassification
from .__objectPersistence import ObjectPersistence
from .__objectResult import ObjectResult
from .__objectTaxonomy import ObjectTaxonomy


# ==================================================================================
class GameObjectPolicyCore:
    def __init__(
        self,
        detector: iObjectDetector,
        classifier: iObjectClassifier,
        taxonomy: ObjectTaxonomy | None = None,
        persistence: ObjectPersistence | None = None,
    ) -> None:
        self._detector = detector
        self._classifier = classifier
        self._taxonomy = taxonomy or ObjectTaxonomy()
        self._persistence = persistence or ObjectPersistence()

    @property
    def Taxonomy(self) -> ObjectTaxonomy:
        return self._taxonomy

    def ProcessFrame(
        self, frame: Any, screenId: str, sessionId: str, frameIndex: int
    ) -> tuple[ObjectResult, ...]:
        lDetections = self._detector.DetectAndTrack(frame, screenId, sessionId)
        lClassifications: dict[str, ObjectClassification] = {}

        for lDetection in lDetections:
            lClassification = self._classifier.Classify(
                frame, lDetection, self._taxonomy
            )

            if lClassification is not None:
                if not self._taxonomy.Contains(lClassification.categoryId):
                    raise KeyError(
                        f'Classifier returned unknown category: {lClassification.categoryId}'
                    )

                lClassifications[lDetection.trackId] = lClassification

        return self._persistence.Update(
            screenId,
            sessionId,
            frameIndex,
            lDetections,
            lClassifications,
            self._taxonomy,
        )

    def GetRecords(
        self, screenId: str, sessionId: str, includeInvisible: bool = True
    ) -> tuple[ObjectResult, ...]:
        return self._persistence.GetRecords(
            screenId, sessionId, includeInvisible
        )

    def ResetSession(self, screenId: str, sessionId: str) -> None:
        self._persistence.ClearScope(screenId, sessionId)
