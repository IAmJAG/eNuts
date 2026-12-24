# ==================================================================================
import numpy as np

# ==================================================================================
IMAGE_SIZE: int = 64
INPUT_CHANNELS: int = 3
FEATURE_DIMENSION: int = 64

BATCH_SIZE: int = 32
LEARNING_RATE: float = 0.001
VALIDATION_RATIO: float = 0.2

ID_VERSION: str = "VERSION"
ID_MODELSTATE: str = "MODELSTATE"
ID_CLASSES: str = "CLASSES"
ID_OPTIONS: str = "OPTIONS"
ID_IMAGE_SIZE: str = "IMAGE_SIZE"
ID_INPUT_CHANNELS: str = "INPUT_CHANNELS"
ID_COLOR_SPACE: str = "COLOR_SPACE"
ID_NORMALIZATION: str = "NORMALIZATION"
# ==================================================================================

# ==================================================================================
def collateBatch(samples: list[tuple[np.ndarray, int]]) -> tuple[np.ndarray, np.ndarray]:
    images, labels = zip(*samples)
    return (np.ascontiguousarray(np.stack(images), dtype=np.float32),np.asarray(labels, dtype=np.int64))
# ==================================================================================
