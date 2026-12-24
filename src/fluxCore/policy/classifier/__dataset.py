# ==================================================================================
from pathlib import Path

# ==================================================================================
import numpy as np

# ==================================================================================
from cv2 import COLOR_BGR2RGB, IMREAD_COLOR, INTER_AREA, cvtColor, imread, resize
from cv2.typing import MatLike

# ==================================================================================
from torch.utils.data import Dataset

# ==================================================================================
from .__utilities import IMAGE_SIZE


# ==================================================================================
class JCDataset(Dataset):
    def __init__(self, samples: list[tuple[Path, int]]) -> None:
        self._samples = samples

    @property
    def samples(self) -> list[tuple[Path, int]]:
        return self._samples

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, index: int) -> tuple[np.ndarray, int]:
        path, classId = self._samples[index]
        image: MatLike = imread(str(path), IMREAD_COLOR)

        if image is None: warning(f"Unable to read image: {path}")

        image = cvtColor(image, COLOR_BGR2RGB)
        image = resize(image, (IMAGE_SIZE, IMAGE_SIZE), interpolation=INTER_AREA)
        image = image.transpose(2, 0, 1).astype(np.float32) / 255.0

        return np.ascontiguousarray(image), classId
