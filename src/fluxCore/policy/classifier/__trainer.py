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
from jAGFx.logging import trace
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
    def __init__(
        self,
        datasetPath: str | Path,
        checkpointPath: str | Path,
        device: Optional[Union[str, torch.device]] = "cpu",
        dataRoot: Path | str = Path("D:/WS/dataLab"),
    ) -> None:
        self._datasetPath = Path(datasetPath)
        self._checkpointPath = Path(checkpointPath)
        self._dataRoot = Path(dataRoot)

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

        # Original samples are split before balancing: only the training split
        # is balanced; validation is never balanced or augmented. Class weights
        # default to uniform (None); explicit classWeights is the only override.
        originalTrainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            self._prepareTrainingData(validationRatio, seed)
        )

        if progressCallback is not None:
            try:
                progressCallback({
                    "type": "start",
                    "total_samples": sum(originalClassCounts.values()),
                    "per_class": {self._classes[i]: originalClassCounts.get(i, 0) for i in range(len(self._classes))},
                    "original_train_samples": len(originalTrainSamples),
                    "original_validation_samples": len(validationSamples),
                    "balanced_train_samples": len(balancedTrainSamples),
                    "epochs": epochs,
                })
            except Exception:
                pass


        weightTensor = self._resolveClassWeights(
            classWeights, self._classes, self._device,
        )
        
        trainDataset = JCDataset(balancedTrainSamples, transform=defaultTrainTransform)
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

        history: list[dict[str, object]] = []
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

        final = self._evaluate(validationLoader, criterion)
        finalEntry = {
            "type": "final",
            "epoch": float(epochs),
            "validation_loss": final["loss"],
            "validation_accuracy": final["accuracy"],
            "per_class": final["per_class"],
            "confusion_matrix": final["confusion_matrix"],
            "class_names": final["class_names"],
            "validation_samples": final["samples"],
        }
        history.append(finalEntry)

        if progressCallback is not None:
            try:
                progressCallback({"type": "final", **finalEntry})
            except Exception:
                pass

        self._save()

        return history

    # ==============================================================================
    def _loadSamples(self) -> tuple[list[str], list[tuple[Path, int]]]:
        if not self._datasetPath.is_dir(): raise FileNotFoundError(self._datasetPath)

        extensions = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
        manifestPath = self._datasetPath / "manifest.json" if (self._datasetPath / "manifest.json").is_file() else None
        # dataset root may be assets/dataset/<dataset> (manifest) or dataLab root; handle both
        if manifestPath is None:
            pass

        if manifestPath is None:
            candidate = self._datasetPath / "manifest.json"
            if candidate.is_file(): manifestPath = candidate
            
        if manifestPath is None or not manifestPath.is_file():
            candidate = self._datasetPath / ".assets" / "dataset" / self._datasetPath.name / "manifest.json"
            pass

        if manifestPath is None or not manifestPath.is_file():
            raise FileNotFoundError("manifest.json not found")

        import json
        manifest = json.loads(manifestPath.read_text(encoding="utf-8"))
        if manifest.get("VERSION") != 1: raise ValueError("Unsupported manifest version")
        datasetName = manifest.get("DATASET")
        imageDirRel = manifest.get("IMAGE_DIRECTORY")
        classesMap = manifest.get("CLASSES")
        if not isinstance(classesMap, dict): raise ValueError("Invalid CLASSES mapping")

        # resolve image directory relative to the dataset data root and
        # IMAGE_DIRECTORY from the manifest (no hardcoded dataLab path).
        dataRoot = self._dataRoot / str(datasetName)
        imageDir = (dataRoot / imageDirRel).resolve() if imageDirRel else None
        if imageDir is None or not imageDir.is_dir(): raise FileNotFoundError(imageDir)

        def _classSortKey(name: str) -> tuple[int, str]:
            entry = classesMap.get(name, {})
            idx = entry.get("index") if isinstance(entry, dict) else None
            if not isinstance(idx, int) or idx < 0:
                idx = 10**9
            return (idx, name)

        classes = sorted(classesMap.keys(), key=_classSortKey)
        if len(classes) < 2: raise ValueError("At least two classes required")

        # Duplicate permanent class indexes are rejected.
        classIndexes = [
            classesMap[c].get("index")
            for c in classes
            if isinstance(classesMap.get(c), dict)
        ]
        if len(classIndexes) != len(set(classIndexes)):
            raise ValueError("Duplicate class indexes in manifest")

        samples: list[tuple[Path, int]] = []
        for classId, className in enumerate(classes):
            entry = classesMap.get(className, {})
            if not isinstance(entry, dict): raise ValueError(f"Invalid class entry for '{className}'")
            images = entry.get("images")
            if not isinstance(images, dict) or len(images) < 2:
                raise ValueError(f"Class '{className}' needs at least two images")
            for key in images:
                if not (isinstance(key, str) and len(key) == 7 and key.isdigit()):
                    raise ValueError(f"Invalid image key '{key}' for class '{className}'")
            files = list(images.values())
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
    def _prepareTrainingData(
        self, validationRatio: float, seed: int,
    ) -> tuple[list[tuple[Path, int]], list[tuple[Path, int]], list[tuple[Path, int]], dict[int, int]]:
        self._classes, samples = self._loadSamples()

        originalClassCounts: dict[int, int] = {}
        for _, classId in samples:
            originalClassCounts[classId] = originalClassCounts.get(classId, 0) + 1

        trainSamples, validationSamples = self._splitSamples(
            samples, validationRatio, seed,
        )

        balancedTrainSamples = self._balanceSamples(trainSamples)

        return trainSamples, validationSamples, balancedTrainSamples, originalClassCounts

    # ==============================================================================
    @staticmethod
    def _balanceSamples(
        samples: list[tuple[Path, int]],
    ) -> list[tuple[Path, int]]:
        """Duplicate lesser-count samples so every class has an equal sample count.

        TRAINING-ONLY: may duplicate original training samples. Validation samples
        must never be passed through this method.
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
        classes: list[str],
        device: torch.device,
    ) -> Optional[torch.Tensor]:
        """Resolve per-class CrossEntropyLoss weights.

        ``None`` (default) -> uniform weighting (returns None, so
        CrossEntropyLoss uses uniform weights).

        A list is aligned to ``classes`` (sorted class-name order). A dict is
        keyed by class name. The returned tensor is ordered by ``classes`` and
        lives on ``device``. Returns None when uniform weighting is requested.
        """
        if classWeights is None:
            return None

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
    def _evaluate(self, loader: DataLoader, criterion: nn.Module) -> dict[str, object]:
        assert self._module is not None
        self._module.eval()
        totalLoss = 0.0
        correct = 0
        total = 0
        perClass: dict[int, dict[str, int]] = {i: {"correct": 0, "total": 0} for i in range(len(self._classes))}
        confusion = [[0 for _ in range(len(self._classes))] for _ in range(len(self._classes))]
        with torch.inference_mode():
            for images, labels in loader:
                labelTensor = torch.from_numpy(labels).to(self._device)
                logits = self._module(images)
                loss = criterion(logits, labelTensor)
                preds = logits.argmax(dim=1)
                batchCount = len(labels)
                totalLoss += loss.item() * batchCount
                correct += (preds == labelTensor).sum().item()
                total += batchCount
                for t, p in zip(labelTensor.tolist(), preds.tolist()):
                    confusion[t][p] += 1
                    perClass[t]["total"] += 1
                    if t == p:
                        perClass[t]["correct"] += 1
        lossVal = (totalLoss / total) if total else 0.0
        accVal = (correct / total) if total else 0.0
        perClassOut = {}
        for i, name in enumerate(self._classes):
            c = perClass[i]["correct"]
            t = perClass[i]["total"]
            perClassOut[name] = {"correct": c, "total": t, "accuracy": (c / t) if t else 0.0}
        samples = total
        return {
            "loss": lossVal,
            "accuracy": accVal,
            "per_class": perClassOut,
            "confusion_matrix": confusion,
            "class_names": list(self._classes),
            "samples": samples,
        }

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
