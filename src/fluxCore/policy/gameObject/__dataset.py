# ==================================================================================
from __future__ import annotations

# ==================================================================================
from pathlib import Path

# ==================================================================================
import cv2
import numpy as np

# ==================================================================================
from torch import Tensor, from_numpy
from torch.utils.data import Dataset

# ==================================================================================
from .__utilities import (
    DEFAULT_IMAGE_HEIGHT,
    DEFAULT_IMAGE_WIDTH,
    IMAGE_EXTENSIONS,
    LABEL_EXTENSION,
)

# ==================================================================================


class GameObjectDataset(Dataset):
    """Map-style dataset for object detection samples.

    Samples are ``(imagePath, labelPath)`` pairs discovered under an
    ``images/`` + ``labels/`` tree (see ``GameObjectTrainer`` for the expected
    layout). Labels are YOLO-style sidecar files: one object per line as
    ``class cx cy w h`` with coordinates normalized to ``[0, 1]``. Images
    without a sidecar label are treated as having zero ground-truth objects.

    ``__getitem__`` returns
    ``(image [3,H,W] float32 in [0, 1], bboxes [N,4] float32 cxcywh,
    classes [N] int64)``.
    """

    def __init__(
        self,
        samples: list[tuple[Path, Path | None]],
        imageWidth: int = DEFAULT_IMAGE_WIDTH,
        imageHeight: int = DEFAULT_IMAGE_HEIGHT,
    ) -> None:
        self._samples = samples
        self._imageWidth = imageWidth
        self._imageHeight = imageHeight

    @property
    def samples(self) -> list[tuple[Path, Path | None]]:
        return self._samples

    @property
    def imageWidth(self) -> int:
        return self._imageWidth

    @property
    def imageHeight(self) -> int:
        return self._imageHeight

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, index: int) -> tuple[Tensor, Tensor, Tensor]:
        imagePath, labelPath = self._samples[index]
        image = self._readImage(imagePath)
        if labelPath is not None:
            bboxes, classes = self._readLabel(labelPath)
        else:
            bboxes = np.empty((0, 4), dtype=np.float32)
            classes = np.empty((0,), dtype=np.int64)

        return (
            from_numpy(np.ascontiguousarray(image)),
            from_numpy(np.ascontiguousarray(bboxes)),
            from_numpy(np.ascontiguousarray(classes)),
        )

    # ------------------------------------------------------------------------------
    @staticmethod
    def discoverSamples(
        datasetPath: str | Path,
    ) -> tuple[list[str], list[tuple[Path, Path | None]]]:
        """Discover ``(image, label)`` samples and class names under ``datasetPath``.

        Requires ``classes.txt`` next to ``images/``/``labels/``. Class ids are
        the line order in ``classes.txt``.
        """
        root = Path(datasetPath)
        if not root.is_dir():
            raise FileNotFoundError(f"Dataset root not found: {root}")

        classesPath = root / "classes.txt"
        if not classesPath.is_file():
            raise FileNotFoundError(f"classes.txt not found in {root}")

        classes = [
            line.strip()
            for line in classesPath.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if len(classes) < 1:
            raise ValueError("classes.txt must define at least one class")

        imageDir = root / "images"
        labelDir = root / "labels"
        if not imageDir.is_dir():
            raise FileNotFoundError(f"images/ directory not found: {imageDir}")

        imagePaths = sorted(
            path
            for path in imageDir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        )
        if len(imagePaths) < 1:
            raise ValueError(f"No images found in {imageDir}")

        samples: list[tuple[Path, Path | None]] = []
        for imagePath in imagePaths:
            labelPath: Path | None = None
            if labelDir.is_dir():
                candidate = labelDir / imagePath.with_suffix(LABEL_EXTENSION).name
                if candidate.is_file():
                    labelPath = candidate
            samples.append((imagePath, labelPath))

        return classes, samples

    # ------------------------------------------------------------------------------
    def _readImage(self, path: Path) -> np.ndarray:
        image = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Unable to read image: {path}")

        if image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
        else:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        image = cv2.resize(
            image,
            (self._imageWidth, self._imageHeight),
            interpolation=cv2.INTER_AREA,
        )
        image = image.transpose(2, 0, 1).astype(np.float32) / 255.0
        return np.ascontiguousarray(image)

    @staticmethod
    def _readLabel(path: Path) -> tuple[np.ndarray, np.ndarray]:
        bboxes: list[list[float]] = []
        classes: list[int] = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) < 5:
                continue
            classId, cx, cy, w, h = (float(part) for part in parts[:5])
            bboxes.append([cx, cy, w, h])
            classes.append(int(classId))

        if len(bboxes) == 0:
            return (
                np.empty((0, 4), dtype=np.float32),
                np.empty((0,), dtype=np.int64),
            )

        return (
            np.asarray(bboxes, dtype=np.float32),
            np.asarray(classes, dtype=np.int64),
        )
