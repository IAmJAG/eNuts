# ==================================================================================
from __future__ import annotations

from typing import Any

from ...types.interface.policy.gameObject import iObjectClassifier, iObjectDetector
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
    def taxonomy(self) -> ObjectTaxonomy:
        return self._taxonomy

    def processFrame(
        self, frame: Any, screenId: str, sessionId: str, frameIndex: int
    ) -> tuple[ObjectResult, ...]:
        lDetections = self._detector.detectAndTrack(frame, screenId, sessionId)
        lClassifications: dict[str, ObjectClassification] = {}

        for lDetection in lDetections:
            lClassification = self._classifier.classify(
                frame, lDetection, self._taxonomy
            )

            if lClassification is not None:
                if not self._taxonomy.contains(lClassification.categoryId):
                    raise KeyError(
                        f'Classifier returned unknown category: {lClassification.categoryId}'
                    )

                lClassifications[lDetection.trackId] = lClassification

        return self._persistence.update(
            screenId,
            sessionId,
            frameIndex,
            lDetections,
            lClassifications,
            self._taxonomy,
        )

    def getRecords(
        self, screenId: str, sessionId: str, includeInvisible: bool = True
    ) -> tuple[ObjectResult, ...]:
        return self._persistence.getRecords(
            screenId, sessionId, includeInvisible
        )

    def resetSession(self, screenId: str, sessionId: str) -> None:
        self._persistence.clearScope(screenId, sessionId)
