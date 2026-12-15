# ==================================================================================
from __future__ import annotations

from typing import Any, Mapping, Sequence
from uuid import uuid4

from .__objectClassification import ObjectClassification
from .__objectDetection import ObjectDetection
from .__objectRecord import ObjectRecord
from .__objectResult import ObjectResult
from .__objectTaxonomy import ObjectTaxonomy


# ==================================================================================
class ObjectPersistence:
    def __init__(self) -> None:
        self._records: dict[tuple[str, str, str], ObjectRecord] = {}

    def update(
        self,
        screenId: str,
        sessionId: str,
        frameIndex: int,
        detections: Sequence[ObjectDetection],
        classifications: Mapping[str, ObjectClassification],
        taxonomy: ObjectTaxonomy,
    ) -> tuple[ObjectResult, ...]:
        lTrackIds = [lDetection.trackId for lDetection in detections]
        if len(lTrackIds) != len(set(lTrackIds)):
            raise ValueError('Duplicate TrackId in frame.')

        lSeen: set[tuple[str, str, str]] = set()
        lResults: list[ObjectResult] = []

        for lDetection in detections:
            lKey = (screenId, sessionId, lDetection.trackId)

            lSeen.add(lKey)
            lClassification = classifications.get(lDetection.trackId)
            lCategoryId = lClassification.categoryId if lClassification else None
            lCategoryPath = (
                taxonomy.getPath(lCategoryId)
                if lCategoryId and taxonomy.contains(lCategoryId)
                else ()
            )

            lRecord = self._records.get(lKey)

            if lRecord is None:
                lRecord = ObjectRecord(
                    recordId=str(uuid4()),
                    screenId=screenId,
                    sessionId=sessionId,
                    trackId=lDetection.trackId,
                    boundingBox=lDetection.boundingBox,
                    categoryId=lCategoryId,
                    categoryPath=lCategoryPath,
                    detectionConfidence=lDetection.confidence,
                    classificationConfidence=(
                        lClassification.confidence if lClassification else None
                    ),
                    firstSeenFrame=frameIndex,
                    lastSeenFrame=frameIndex,
                    attributes=dict(lDetection.metadata),
                )
                self._records[lKey] = lRecord
            else:
                lRecord.boundingBox = lDetection.boundingBox
                lRecord.categoryId = lCategoryId
                lRecord.categoryPath = lCategoryPath
                lRecord.detectionConfidence = lDetection.confidence
                lRecord.classificationConfidence = (
                    lClassification.confidence if lClassification else None
                )
                lRecord.lastSeenFrame = frameIndex
                lRecord.visible = True
                lRecord.attributes.update(lDetection.metadata)

            if lClassification:
                lRecord.attributes.update(lClassification.attributes)

            lResults.append(self._toResult(lRecord))

        for lKey, lRecord in self._records.items():
            if lKey[0] == screenId and lKey[1] == sessionId and lKey not in lSeen:
                lRecord.visible = False

        return tuple(lResults)

    def getRecords(
        self, screenId: str, sessionId: str, includeInvisible: bool = True
    ) -> tuple[ObjectResult, ...]:
        return tuple(
            self._toResult(lRecord)
            for lKey, lRecord in self._records.items()
            if lKey[0] == screenId
            and lKey[1] == sessionId
            and (includeInvisible or lRecord.visible)
        )

    def clearScope(self, screenId: str, sessionId: str) -> None:
        lKeys = [
            lKey for lKey in self._records
            if lKey[0] == screenId and lKey[1] == sessionId
        ]

        for lKey in lKeys:
            del self._records[lKey]

    def _toResult(self, record: ObjectRecord) -> ObjectResult:
        return ObjectResult(
            recordId=record.recordId,
            trackId=record.trackId,
            boundingBox=record.boundingBox,
            categoryId=record.categoryId,
            categoryPath=record.categoryPath,
            detectionConfidence=record.detectionConfidence,
            classificationConfidence=record.classificationConfidence,
            firstSeenFrame=record.firstSeenFrame,
            lastSeenFrame=record.lastSeenFrame,
            visible=record.visible,
            attributes=dict(record.attributes),
        )
