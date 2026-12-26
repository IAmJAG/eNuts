# ==================================================================================
from pathlib import Path
import warnings

# ==================================================================================
import numpy as np

# ==================================================================================
from cv2 import (
    COLOR_BGR2RGB,
    BORDER_REFLECT,
    getRotationMatrix2D,
    IMREAD_COLOR,
    INTER_AREA,
    warpAffine,
    cvtColor,
    imread,
    resize,
)
from cv2.typing import MatLike

# ==================================================================================
from torch.utils.data import Dataset

# ==================================================================================
from .__utilities import IMAGE_SIZE


# ==================================================================================
def randomHorizontalFlip(image: np.ndarray, p: float = 0.5) -> np.ndarray:
    """Randomly flip the image horizontally (along the width axis)."""
    if np.random.rand() < p:
        image = np.flip(image, axis=2).copy()
    return image


def randomRotate(image: np.ndarray, degrees: float = 10.0) -> np.ndarray:
    """Randomly rotate the image within [-degrees, degrees] around its center."""
    angle = float(np.random.uniform(-degrees, degrees))
    h, w = image.shape[1], image.shape[2]
    matrix = getRotationMatrix2D((w / 2.0, h / 2.0), angle, 1.0)

    channels = [
        warpAffine(image[c], matrix, (w, h), flags=INTER_AREA, borderMode=BORDER_REFLECT)
        for c in range(image.shape[0])
    ]
    return np.stack(channels, axis=0).astype(np.float32)


def randomBrightness(image: np.ndarray, factor: float = 0.1) -> np.ndarray:
    """Randomly scale brightness by a factor in [1-factor, 1+factor], clipped to [0, 1]."""
    alpha = 1.0 + float(np.random.uniform(-factor, factor))
    image = np.clip(image * alpha, 0.0, 1.0).astype(np.float32)
    return image


def defaultTrainTransform(image: np.ndarray) -> np.ndarray:
    """Default on-load augmentation pipeline for training samples."""
    image = randomHorizontalFlip(image, p=0.5)
    image = randomRotate(image, degrees=10.0)
    image = randomBrightness(image, factor=0.1)
    return image


# ==================================================================================
class JCDataset(Dataset):
    def __init__(
        self,
        samples: list[tuple[Path, int]],
        transform=None,
    ) -> None:
        self._samples = samples
        self._transform = transform

    @property
    def samples(self) -> list[tuple[Path, int]]:
        return self._samples

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, index: int) -> tuple[np.ndarray, int]:
        path, classId = self._samples[index]
        image: MatLike = imread(str(path), IMREAD_COLOR)

        if image is None:
            warnings.warn(f"Unable to read image: {path}")
            image = np.zeros((IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)

        image = cvtColor(image, COLOR_BGR2RGB)
        image = resize(image, (IMAGE_SIZE, IMAGE_SIZE), interpolation=INTER_AREA)
        image = image.transpose(2, 0, 1).astype(np.float32) / 255.0

        if self._transform is not None:
            image = self._transform(image)

        return np.ascontiguousarray(image), classId
