# ==================================================================================
import numpy as np

# ==================================================================================
from torch import Tensor, from_numpy, nn, no_grad

# ==================================================================================
from .__utilities import FEATURE_DIMENSION


# ==================================================================================
class Model(nn.Module):
    def __init__(self, classes: int) -> None:
        super().__init__()
        if classes < 1: raise ValueError("number of classes must be greater than zero")

        self._features = nn.Sequential(
            nn.Conv2d(3, 16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
        )

        self._classifier = nn.Linear(FEATURE_DIMENSION, classes)

    @property
    def classes(self) -> int:
        return self._classifier.out_features

    def forward(self, batch: np.ndarray) -> Tensor:
        if not isinstance(batch, np.ndarray): raise TypeError("Expected numpy.ndarray")
        if batch.dtype != np.float32: batch = batch.astype(np.float32, copy=False)
        tensor = from_numpy(np.ascontiguousarray(batch)).to(self._classifier.weight.device)
        features = self._features(tensor)
        return self._classifier(features)

    def expandClasses(self, classes: int) -> None:
        if classes <= self.classes: 
            raise ValueError("New class count must exceed the existing class count")

        oldHead = self._classifier
        newHead = nn.Linear(
            FEATURE_DIMENSION, classes,
            device=oldHead.weight.device,
            dtype=oldHead.weight.dtype,
        )

        with no_grad():
            newHead.weight[: self.classes].copy_(oldHead.weight)
            newHead.bias[: self.classes].copy_(oldHead.bias)

        self._classifier = newHead
