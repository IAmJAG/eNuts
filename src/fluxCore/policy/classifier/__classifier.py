# ==================================================================================
from pathlib import Path
from typing import Optional, Union

# ==================================================================================
import numpy as np
import torch

# ==================================================================================
from cv2 import (
    COLOR_BGR2RGB,
    COLOR_BGRA2RGB,
    COLOR_GRAY2RGB,
    INTER_AREA,
    cvtColor,
    resize,
)

# ==================================================================================
from torch import device as torchDevice

# ==================================================================================
from .__model import Model
from .__utilities import ID_CLASSES, ID_MODELSTATE, IMAGE_SIZE


# ==================================================================================
class Classifier:
    def __init__(self, path: str | Path, device: Optional[Union[str, torchDevice]] = None) -> None:        
        device: torchDevice = device if device is not None else ("cuda" if torch.cuda.is_available() else "cpu")
        
        checkPoint = torch.load(path, map_location=self._device,weights_only=True)
        classes: list[str] = checkPoint[ID_CLASSES]

        module = Model(len(classes)).to(device)    
        module.load_state_dict(checkPoint[ID_MODELSTATE])
        module.eval()

        self._module: Model = module
        self._classes: list[str] = classes        
        self._device: torchDevice = device

    @property
    def classes(self) -> list[str]:
        return self._classes.copy()

    @property
    def device(self) -> torchDevice:
        return self._device

    def infer(self,images: list[np.ndarray]) -> list[dict]:
        if not images: return []
        batch = self._prepareBatch(images)

        with torch.inference_mode():
            logits = self._module(batch)
            probabilities = torch.softmax(logits, dim=1)
            confidence, classIds = probabilities.max(dim=1)

        classIds = classIds.cpu().numpy()
        confidence = confidence.cpu().numpy()

        return [
            {
                "id": int(classId),
                "class": self._classes[int(classId)],
                "confidence": float(score),
            }
            for classId, score in zip(classIds, confidence)
        ]

    def _prepareBatch(self, images: list[np.ndarray]) -> np.ndarray:
        batch = np.empty((len(images), 3, IMAGE_SIZE, IMAGE_SIZE,), dtype=np.float32)        
        for index, image in enumerate(images):
            if not isinstance(image, np.ndarray): raise TypeError(f"Image {index} must be ndarray")

            if image.size == 0: raise ValueError(f"Image {index} is empty")

            if image.ndim == 2: image = cvtColor(image, COLOR_GRAY2RGB)
            elif image.ndim == 3 and image.shape[2] == 4: image = cvtColor(image, COLOR_BGRA2RGB)
            elif image.ndim == 3 and image.shape[2] == 3: image = cvtColor(image, COLOR_BGR2RGB)
            else: raise ValueError(f"Unsupported image shape: {image.shape}")

            image = resize( image, (IMAGE_SIZE, IMAGE_SIZE), interpolation=INTER_AREA)
            batch[index] = image.transpose(2, 0, 1) / 255.0

        return batch

