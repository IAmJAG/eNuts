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
from .__dataset import JCDataset, defaultTrainTransform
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
        classWeights: Optional[Union[list[float], dict[str, float]]] = None,
        labelSmoothing: float = 0.0,
        progressCallback=None,
    ) -> list[dict[str, float]]:
        
        if epochs < 1: raise ValueError("epochs must be greater than zero")
        if batchSize < 1: raise ValueError("batchSize must be greater than zero")
        if not 0.0 < validationRatio < 1.0: raise ValueError("validationRatio must be between 0 and 1")
        if not 0.0 <= labelSmoothing < 1.0: raise ValueError("labelSmoothing must be in [0, 1)")

        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)

        if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)

        self._classes, samples = self._loadSamples()
        # Class weights must be derived from the *pre-balance* class frequencies.
        # Count-balancing equalizes the loader by duplicating samples, but
        # duplication adds no information; weighting compensates for the original
        # under-sampling so an under-represented (e.g. no-variation) class is
        # actually favored instead of being drowned out by the varied class.
        classCounts: dict[int, int] = {}
        for _, classId in samples:
            classCounts[classId] = classCounts.get(classId, 0) + 1

        if progressCallback is not None:
            try:
                progressCallback({
                    "type": "start",
                    "total_samples": len(samples),
                    "per_class": {self._classes[i]: classCounts.get(i, 0) for i in range(len(self._classes))},
                    "epochs": epochs,
                })
            except Exception:
                pass


        weightTensor = self._resolveClassWeights(
            classWeights, classCounts, self._classes, self._device,
        )

        samples = self._balanceSamples(samples)
        trainSamples, validationSamples = self._splitSamples(
            samples, validationRatio, seed
        )

        trainDataset = JCDataset(trainSamples, transform=defaultTrainTransform)
        validationDataset = JCDataset(validationSamples)

        trainLoader = DataLoader(
            trainDataset, batch_size=batchSize,
            shuffle=True, num_workers=0,collate_fn=collateBatch
        )

        validationLoader = DataLoader(
            validationDataset, batch_size=batchSize, shuffle=False,
            num_workers=0, collate_fn=collateBatch,
        )

        self._module = Model(classes=len(self._classes)).to(self._device)
        criterion = nn.CrossEntropyLoss(
            weight=weightTensor, label_smoothing=labelSmoothing,
        )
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

            if progressCallback is not None:
                try:
                    progressCallback({
                        "type": "epoch",
                        "epoch": epoch + 1,
                        "epochs": epochs,
                        **metrics,
                    })
                except Exception:
                    pass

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
        manifestPath = self._datasetPath / "classes.json" if (self._datasetPath / "classes.json").is_file() else None
        # dataset root may be assets/dataset/<dataset> (manifest) or dataLab root; handle both
        if manifestPath is None:
            # try parent? assume datasetPath is manifest dir's parent? 
            pass

        # If datasetPath points to manifest directory's parent? We'll search
        if manifestPath is None:
            candidate = self._datasetPath / "classes.json"
            if candidate.is_file(): manifestPath = candidate
            
        if manifestPath is None or not manifestPath.is_file():
            # maybe datasetPath is dataLab dataset root
            candidate = self._datasetPath / ".assets" / "dataset" / self._datasetPath.name / "classes.json"
            # fallback not likely
            pass

        if manifestPath is None or not manifestPath.is_file():
            raise FileNotFoundError("classes.json not found")

        import json
        manifest = json.loads(manifestPath.read_text(encoding="utf-8"))
        if manifest.get("VERSION") != 1: raise ValueError("Unsupported manifest version")
        datasetName = manifest.get("DATASET")
        imageDirRel = manifest.get("IMAGE_DIRECTORY")
        classesMap = manifest.get("CLASSES")
        if not isinstance(classesMap, dict): raise ValueError("Invalid CLASSES mapping")

        # resolve image directory relative to dataset root (dataLab dataset root)
        # dataset root for images: D:/WS/dataLab/<dataset>
        dataRoot = Path("D:/WS/dataLab") / str(datasetName)
        imageDir = (dataRoot / imageDirRel).resolve() if imageDirRel else None
        if imageDir is None or not imageDir.is_dir(): raise FileNotFoundError(imageDir)

        classes = sorted(classesMap.keys())
        if len(classes) < 2: raise ValueError("At least two classes required")

        samples: list[tuple[Path, int]] = []
        for classId, className in enumerate(classes):
            files = classesMap.get(className, [])
            if not isinstance(files, list) or len(files) < 2:
                raise ValueError(f"Class '{className}' needs at least two images")
            for name in files:
                if name in (None,) or not isinstance(name, str):
                    raise ValueError("Invalid filename")
                if Path(name).suffix.lower() not in extensions:
                    raise ValueError(f"Unsupported image extension: {name}")
                imgPath = imageDir / name
                if not imgPath.is_file():
                    raise FileNotFoundError(imgPath)
                samples.append((imgPath, classId))

        self._classes = classes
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
    @staticmethod
    def _balanceSamples(
        samples: list[tuple[Path, int]],
    ) -> list[tuple[Path, int]]:
        """Duplicate lesser-count samples so every class has an equal sample count.

        The class with the most samples defines the target count. Every other
        class is brought up to that count by randomly duplicating (with
        replacement) its existing samples. This prevents the majority class from
        dominating the loss during training.
        """
        byClass: dict[int, list[tuple[Path, int]]] = {}
        for sample in samples:
            byClass.setdefault(sample[1], []).append(sample)

        if not byClass:
            return samples

        maxCount = max(len(classSamples) for classSamples in byClass.values())
        balanced: list[tuple[Path, int]] = []

        for classId in sorted(byClass):
            classSamples = byClass[classId]
            balanced.extend(classSamples)

            needed = maxCount - len(classSamples)
            if needed > 0:
                balanced.extend(random.choices(classSamples, k=needed))

        random.shuffle(balanced)
        return balanced

    # ==============================================================================
    @staticmethod
    def _resolveClassWeights(
        classWeights: Optional[Union[list[float], dict[str, float]]],
        classCounts: dict[int, int],
        classes: list[str],
        device: torch.device,
    ) -> Optional[torch.Tensor]:
        """Resolve per-class CrossEntropyLoss weights.

        ``None`` (default) -> automatic inverse-frequency weights derived from
        the *pre-balance* class counts, normalized so the mean weight is 1.
        This up-weights under-represented classes even after count-balancing
        equalizes the loader, because balancing duplicates samples without
        adding information.

        A list is aligned to ``classes`` (sorted class-name order). A dict is
        keyed by class name. The returned tensor is ordered by ``classes`` and
        lives on ``device``. Returns None when uniform weighting is requested.
        """
        if classWeights is None:
            if not classCounts:
                return None
            numClasses = len(classes)
            raw = [1.0 / float(classCounts.get(i, 1)) for i in range(numClasses)]
            mean = sum(raw) / numClasses
            weights = [w / mean for w in raw]
            return torch.tensor(weights, dtype=torch.float32, device=device)

        if isinstance(classWeights, dict):
            weights = [float(classWeights.get(name, 1.0)) for name in classes]
        else:
            weights = [float(w) for w in classWeights]
            if len(weights) != len(classes):
                raise ValueError(
                    f"classWeights length {len(weights)} != class count {len(classes)}"
                )
        if any(w <= 0.0 for w in weights):
            raise ValueError("classWeights must all be greater than zero")
        return torch.tensor(weights, dtype=torch.float32, device=device)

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
