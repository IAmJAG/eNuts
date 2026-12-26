# ==================================================================================
from __future__ import annotations

# ==================================================================================
import torch

# ==================================================================================
# Inference / training geometry (matches GameObjectCore warmup + letterBox target).
# ==================================================================================
DEFAULT_IMAGE_WIDTH: int = 640
DEFAULT_IMAGE_HEIGHT: int = 384

# ==================================================================================
# Training defaults.
# ==================================================================================
DEFAULT_BATCH_SIZE: int = 16
DEFAULT_EPOCHS: int = 30
DEFAULT_LEARNING_RATE: float = 1e-3
DEFAULT_VALIDATION_RATIO: float = 0.2
DEFAULT_SEED: int = 42
DEFAULT_CONFIDENCE: float = 0.25

# ==================================================================================
# Checkpoint keys (GameObjectCore save/load contract).
# ==================================================================================
ID_VERSION: str = "VERSION"
ID_MODELSTATE: str = "MODELSTATE"
ID_CLASSES: str = "CLASSES"
ID_IMAGE_SIZE: str = "IMAGE_SIZE"
ID_IMAGE_WIDTH: str = "WIDTH"
ID_IMAGE_HEIGHT: str = "HEIGHT"

# ==================================================================================
# On-disk dataset layout expected by GameObjectTrainer:
#
#   <root>/
#       classes.txt          one class name per line
#       images/              <stem>.jpg | .png | ...
#       labels/              <stem>.txt  (YOLO style: class cx cy w h, normalized)
#
# ==================================================================================
IMAGE_EXTENSIONS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".webp"})
LABEL_EXTENSION: str = ".txt"
CLASSES_FILENAME: str = "classes.txt"
TRAIN_IMAGE_DIRNAME: str = "images"
TRAIN_LABEL_DIRNAME: str = "labels"

# ==================================================================================


def collateBatch(
    samples: list[tuple],
) -> tuple:
    """Collate variable-length detection samples into padded tensors.

    Each sample is ``(image [3,H,W] float32, bboxes [N,4] float32 cxcywh,
    classes [N] int64)``. Images are stacked; bboxes/classes are right-padded
    (zeros / -1) to the largest ``N`` in the batch and a per-image count vector
    is returned so loss/metric code can ignore padding.
    """
    images = [sample[0] for sample in samples]
    bboxes = [sample[1] for sample in samples]
    classes = [sample[2] for sample in samples]

    imageBatch = torch.stack(images, dim=0)

    maxObjects = max((bbox.shape[0] for bbox in bboxes), default=0)
    paddedBboxes = torch.zeros(
        (len(samples), maxObjects, 4), dtype=torch.float32
    )
    paddedClasses = torch.full(
        (len(samples), maxObjects), -1, dtype=torch.int64
    )
    counts = torch.zeros(len(samples), dtype=torch.int64)

    for index, (bbox, cls) in enumerate(zip(bboxes, classes)):
        count = bbox.shape[0]
        counts[index] = count
        if count > 0:
            paddedBboxes[index, :count] = bbox
            paddedClasses[index, :count] = cls

    return imageBatch, paddedBboxes, paddedClasses, counts
