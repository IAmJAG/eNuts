from __future__ import annotations

# ==================================================================================
import os
import random
import tempfile

# ==================================================================================
from pathlib import Path
from typing import Optional, Union

# ==================================================================================
import numpy as np
import torch

# ==================================================================================
from torch import nn
from torch.utils.data import DataLoader

# ==================================================================================
from .__dataset import JCDataset
from .__model import Model
from .__utilities import (
    BATCH_SIZE,
    ID_CLASSES,
    ID_COLOR_SPACE,
    ID_IMAGE_SIZE,
    ID_INPUT_CHANNELS,
    ID_MODELSTATE,
    ID_NORMALIZATION,
    ID_OPTIONS,
    ID_VERSION,
    IMAGE_SIZE,
    LEARNING_RATE,
    VALIDATION_RATIO,
    collateBatch,
)


# ==================================================================================
class Trainer:
    VERSION: int = "0.0.1"
    def __init__( self, datasetPath: str | Path, checkpointPath: str | Path, device: Optional[Union[str, torch.device]] = "cpu") -> None:
        self._datasetPath = Path(datasetPath)
        self._checkpointPath = Path(checkpointPath)

        self._device = torch.device(
            device if device is not None
            else ("cuda" if torch.cuda.is_available() else "cpu")
        )

        if self._device.type == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA is not available")

        self._classes: list[str] = []
        self._module: Optional[Model] = None

    # ==============================================================================
    @property
    def classes(self) -> list[str]:
        return self._classes.copy()

    # ==============================================================================
    @property
    def device(self) -> torch.device:
        return self._device

    # ==============================================================================
    def train(
        self, epochs: int = 30, batchSize: int = BATCH_SIZE,
        learningRate: float = LEARNING_RATE, validationRatio: float = VALIDATION_RATIO,
        seed: int = 42,        
    ) -> list[dict[str, float]]:
        
        if epochs < 1: raise ValueError("epochs must be greater than zero")
        if batchSize < 1: raise ValueError("batchSize must be greater than zero")
        if not 0.0 < validationRatio < 1.0: raise ValueError("validationRatio must be between 0 and 1")

        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)

        if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)

        self._classes, samples = self._loadSamples()
        trainSamples, validationSamples = self._splitSamples(
            samples, validationRatio, seed
        )

        trainDataset = JCDataset(trainSamples)
        validationDataset = JCDataset(validationSamples)

        trainLoader = DataLoader(
            trainDataset, batch_size=batchSize,
            shuffle=True, num_workers=0,collate_fn=collateBatch
        )

        validationLoader = DataLoader(
            validationDataset, batch_size=batchSize, shuffle=False,
            num_workers=0, collate_fn=collateBatch,
        )

        self._module = Model(numClasses=len(self._classes)).to(self._device)
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(
            self._module.parameters(), lr=learningRate,
        )

        history: list[dict[str, float]] = []
        for epoch in range(epochs):
            trainLoss, trainAccuracy = self._trainEpoch(
                trainLoader, criterion, optimizer,
            )

            validationLoss, validationAccuracy = self._validateEpoch(
                validationLoader, criterion,
            )

            metrics = {
                "epoch": float(epoch + 1),
                "train_loss": trainLoss,
                "train_accuracy": trainAccuracy,
                "validation_loss": validationLoss,
                "validation_accuracy": validationAccuracy,
            }

            history.append(metrics)

            trace(
                f"Epoch {epoch + 1}/{epochs} | "
                f"Train loss: {trainLoss:.4f} | "
                f"Train accuracy: {trainAccuracy:.2%} | "
                f"Validation loss: {validationLoss:.4f} | "
                f"Validation accuracy: {validationAccuracy:.2%}"
            )

        self._save()

        return history

    # ==============================================================================
    def _loadSamples(self) -> tuple[list[str], list[tuple[Path, int]]]:
        if not self._datasetPath.is_dir(): raise FileNotFoundError(self._datasetPath)

        extensions = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
        classDirectories = sorted(path for path in self._datasetPath.iterdir() if path.is_dir())

        if len(classDirectories) < 2: raise ValueError("At least two class directories are required")

        classes = [path.name for path in classDirectories]
        samples: list[tuple[Path, int]] = []

        for classId, directory in enumerate(classDirectories):
            images = sorted(
                path
                for path in directory.rglob("*")
                if path.is_file() and path.suffix.lower() in extensions
            )

            if len(images) < 2: raise ValueError(f"Class '{directory.name}' needs at least two images")
            samples.extend((path, classId) for path in images)

        return classes, samples

    # ==============================================================================
    @staticmethod
    def _splitSamples(
        samples: list[tuple[Path, int]], validationRatio: float, seed: int,
    ) -> tuple[list[tuple[Path, int]], list[tuple[Path, int]]]:
        
        rng = random.Random(seed)
        byClass: dict[int, list[tuple[Path, int]]] = {}
        for sample in samples: byClass.setdefault(sample[1], []).append(sample)

        trainSamples = []
        validationSamples = []

        for classSamples in byClass.values():
            rng.shuffle(classSamples)
            validationCount = max(1,int(len(classSamples) * validationRatio))

            validationCount = min(validationCount, len(classSamples) - 1)
            validationSamples.extend(classSamples[:validationCount])
            trainSamples.extend(classSamples[validationCount:])

        rng.shuffle(trainSamples)
        rng.shuffle(validationSamples)

        return trainSamples, validationSamples

    # ==============================================================================
    def _trainEpoch(
        self, 
        loader: DataLoader, criterion: nn.Module,optimizer: torch.optim.Optimizer,
    ) -> tuple[float, float]:
        
        assert self._module is not None

        self._module.train()

        totalLoss = 0.0
        correct = 0
        total = 0

        for images, labels in loader:
            # Image input remains NumPy.
            # Labels are converted internally for PyTorch's loss function.
            labelTensor = torch.from_numpy(labels).to(self._device)
            optimizer.zero_grad(set_to_none=True)

            logits = self._module(images)
            loss = criterion(logits, labelTensor)

            loss.backward()
            optimizer.step()

            batchCount = len(labels)

            totalLoss += loss.item() * batchCount
            correct += (logits.argmax(dim=1) == labelTensor).sum().item()

            total += batchCount

        return totalLoss / total, correct / total

    # ==============================================================================
    def _validateEpoch(self, loader: DataLoader, criterion: nn.Module) -> tuple[float, float]:
        assert self._module is not None

        self._module.eval()
        totalLoss = 0.0
        correct = 0
        total = 0

        with torch.inference_mode():
            for images, labels in loader:
                labelTensor = torch.from_numpy(labels).to(self._device)

                logits = self._module(images)
                loss = criterion(logits, labelTensor)

                batchCount = len(labels)

                totalLoss += loss.item() * batchCount
                correct += (logits.argmax(dim=1) == labelTensor).sum().item()

                total += batchCount

        return totalLoss / total, correct / total

    # ==============================================================================
    def _save(self) -> None:
        assert self._module is not None

        self._checkpointPath.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        checkpoint = {
            ID_VERSION: self.VERSION,
            ID_MODELSTATE: self._module.state_dict(),
            ID_CLASSES: self._classes,
            ID_OPTIONS: {
                ID_IMAGE_SIZE: IMAGE_SIZE,
                ID_INPUT_CHANNELS: 3,
                ID_COLOR_SPACE: "RGB",
                ID_NORMALIZATION: "0-1",
            },
        }

        fd, temporaryPath = tempfile.mkstemp(
            suffix=".tmp",
            dir=self._checkpointPath.parent,
        )

        os.close(fd)

        try:
            torch.save(checkpoint, temporaryPath)
            os.replace(temporaryPath,self._checkpointPath)

        finally:
            if os.path.exists(temporaryPath):
                os.remove(temporaryPath)
