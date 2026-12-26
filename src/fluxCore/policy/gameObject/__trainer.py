# ==================================================================================
from __future__ import annotations

# ==================================================================================
import csv
import os
import random
import tempfile
from pathlib import Path
from typing import Optional, Union

# ==================================================================================
import torch

# ==================================================================================
from ultralytics import YOLO

# ==================================================================================
from .__dataset import GameObjectDataset
from .__gameObjectCore import DEFAULT_YOLO, GameObjectCore
from .__utilities import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_EPOCHS,
    DEFAULT_IMAGE_HEIGHT,
    DEFAULT_IMAGE_WIDTH,
    DEFAULT_LEARNING_RATE,
    DEFAULT_SEED,
    DEFAULT_VALIDATION_RATIO,
    ID_CLASSES,
    ID_IMAGE_HEIGHT,
    ID_IMAGE_SIZE,
    ID_IMAGE_WIDTH,
    ID_MODELSTATE,
    ID_VERSION,
)

# ==================================================================================
TRAIN_FILENAME: str = "train.txt"
VAL_FILENAME: str = "val.txt"
DATA_YAML_FILENAME: str = "data.yaml"
RUNS_DIRNAME: str = "runs"
DETECT_DIRNAME: str = "detect"
RUN_DIRNAME: str = "train"
WEIGHTS_FILENAME: str = "best.pt"
RESULTS_FILENAME: str = "results.csv"


# ==================================================================================
class GameObjectTrainer:
    """Fine-tunes a YOLO detection model and exports a GameObjectCore checkpoint.

    The dataset root is expected to follow the layout produced alongside
    ``GameObjectDataset``:

        <root>/
            classes.txt          one class name per line (class id = line order)
            images/              <stem>.jpg | .png | ...
            labels/              <stem>.txt  (YOLO style: class cx cy w h)

    Training is delegated to ultralytics ``YOLO.train``; the resulting
    ``best.pt`` is converted into the GameObjectCore checkpoint contract
    (``VERSION`` + ``MODELSTATE``) and written atomically to ``checkpointPath``,
    so it can be loaded directly with ``GameObjectCore(checkpointPath, device)``.
    """

    def __init__(
        self,
        datasetPath: str | Path,
        checkpointPath: str | Path,
        device: Optional[Union[str, torch.device]] = "cpu",
        weights: str = DEFAULT_YOLO,
        imageWidth: int = DEFAULT_IMAGE_WIDTH,
        imageHeight: int = DEFAULT_IMAGE_HEIGHT,
    ) -> None:
        self._datasetPath = Path(datasetPath)
        self._checkpointPath = Path(checkpointPath)

        self._device = torch.device(
            device if device is not None else ("cuda" if torch.cuda.is_available() else "cpu")
        )
        if self._device.type == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA is not available")

        self._weights = weights
        self._imageWidth = imageWidth
        self._imageHeight = imageHeight
        self._classes: list[str] = []

    # ==============================================================================
    @property
    def classes(self) -> list[str]:
        return self._classes.copy()

    @property
    def device(self) -> torch.device:
        return self._device

    # ==============================================================================
    def train(
        self,
        epochs: int = DEFAULT_EPOCHS,
        batchSize: int = DEFAULT_BATCH_SIZE,
        learningRate: float = DEFAULT_LEARNING_RATE,
        validationRatio: float = DEFAULT_VALIDATION_RATIO,
        seed: int = DEFAULT_SEED,
    ) -> list[dict]:
        if epochs < 1:
            raise ValueError("epochs must be greater than zero")
        if batchSize < 1:
            raise ValueError("batchSize must be greater than zero")
        if not 0.0 < validationRatio < 1.0:
            raise ValueError("validationRatio must be between 0 and 1")

        random.seed(seed)
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)

        classes, samples = GameObjectDataset.discoverSamples(self._datasetPath)
        if len(samples) < 2:
            raise ValueError("At least two samples are required for training")
        self._classes = classes

        trainSamples, valSamples = self._splitSamples(samples, validationRatio, seed)

        trainListPath = self._writeImageList(TRAIN_FILENAME, trainSamples)
        valListPath = self._writeImageList(VAL_FILENAME, valSamples)
        dataYamlPath = self._writeDataYaml(trainListPath, valListPath)

        ultralyticsDevice: str = "cpu" if self._device.type != "cuda" else str(self._device.index)

        model = YOLO(self._weights)
        model.train(
            data=str(dataYamlPath),
            epochs=epochs,
            imgsz=self._imageWidth,
            batch=batchSize,
            lr0=learningRate,
            device=ultralyticsDevice,
            seed=seed,
            project=str(self._datasetPath / RUNS_DIRNAME),
            name=DETECT_DIRNAME,
            exist_ok=True,
            verbose=False,
            val=True,
        )

        bestPath = self._locateBestWeights()
        self._exportCheckpoint(bestPath)

        history = self._readHistory()
        return history

    # ==============================================================================
    @staticmethod
    def _splitSamples(
        samples: list[tuple[Path, Path | None]],
        validationRatio: float,
        seed: int,
    ) -> tuple[list[tuple[Path, Path | None]], list[tuple[Path, Path | None]]]:
        rng = random.Random(seed)
        shuffled = list(samples)
        rng.shuffle(shuffled)

        validationCount = max(1, int(len(shuffled) * validationRatio))
        validationCount = min(validationCount, len(shuffled) - 1)

        validationSamples = shuffled[:validationCount]
        trainSamples = shuffled[validationCount:]

        rng.shuffle(trainSamples)
        rng.shuffle(validationSamples)

        return trainSamples, validationSamples

    # ==============================================================================
    def _writeImageList(self, filename: str, samples: list[tuple[Path, Path | None]]) -> Path:
        outPath = self._datasetPath / filename
        lines = [str(imagePath.resolve()) for imagePath, _ in samples]
        outPath.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return outPath

    def _writeDataYaml(self, trainListPath: Path, valListPath: Path) -> Path:
        data = {
            "train": str(trainListPath.resolve()),
            "val": str(valListPath.resolve()),
            "nc": len(self._classes),
            "names": self._classes,
        }
        outPath = self._datasetPath / DATA_YAML_FILENAME
        with outPath.open("w", encoding="utf-8") as handle:
            handle.write(f"train: {data['train']}\n")
            handle.write(f"val: {data['val']}\n")
            handle.write(f"nc: {data['nc']}\n")
            handle.write("names: [" + ", ".join(repr(name) for name in data["names"]) + "]\n")
        return outPath

    # ==============================================================================
    def _locateBestWeights(self) -> Path:
        runsDir = self._datasetPath / RUNS_DIRNAME / DETECT_DIRNAME
        if not runsDir.is_dir():
            raise FileNotFoundError(f"No training runs directory found: {runsDir}")

        candidates = sorted(
            runsDir.glob(f"{RUN_DIRNAME}*/weights/{WEIGHTS_FILENAME}"),
            key=lambda path: path.stat().st_mtime,
        )
        if not candidates:
            raise FileNotFoundError(f"No {WEIGHTS_FILENAME} found under {runsDir}")

        return candidates[-1]

    # ==============================================================================
    def _exportCheckpoint(self, bestPath: Path) -> None:
        raw = torch.load(bestPath, map_location="cpu", weights_only=False)
        if not isinstance(raw, dict) or "model" not in raw:
            raise ValueError(f"Invalid ultralytics checkpoint: {bestPath}")

        model = raw["model"]
        while hasattr(model, "module"):
            model = model.module

        stateDict = model.state_dict()
        stateDict = {
            (key[len("module."):] if key.startswith("module.") else key): value
            for key, value in stateDict.items()
        }

        checkpoint = {
            ID_VERSION: GameObjectCore.VERSION,
            ID_MODELSTATE: stateDict,
            ID_CLASSES: self._classes,
            ID_IMAGE_SIZE: {
                ID_IMAGE_WIDTH: self._imageWidth,
                ID_IMAGE_HEIGHT: self._imageHeight,
            },
        }

        self._checkpointPath.parent.mkdir(parents=True, exist_ok=True)

        fd, temporaryPath = tempfile.mkstemp(
            suffix=".tmp",
            dir=self._checkpointPath.parent,
        )
        os.close(fd)
        try:
            torch.save(checkpoint, temporaryPath)
            os.replace(temporaryPath, self._checkpointPath)
        finally:
            if os.path.exists(temporaryPath):
                os.remove(temporaryPath)

    # ==============================================================================
    def _readHistory(self) -> list[dict]:
        runsDir = self._datasetPath / RUNS_DIRNAME / DETECT_DIRNAME
        resultsPath = runsDir / RUN_DIRNAME / RESULTS_FILENAME
        if not resultsPath.is_file():
            # Fall back to the newest run directory when exist_ok reused a folder.
            candidates = sorted(
                runsDir.glob(f"{RUN_DIRNAME}*/{RESULTS_FILENAME}"),
                key=lambda path: path.stat().st_mtime,
            )
            if not candidates:
                return []
            resultsPath = candidates[-1]

        history: list[dict] = []
        with resultsPath.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                entry: dict = {}
                for key, value in row.items():
                    try:
                        entry[key] = float(value)
                    except (TypeError, ValueError):
                        entry[key] = value  # type: ignore[assignment]
                history.append(entry)
        return history
