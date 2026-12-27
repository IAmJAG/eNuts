# ==================================================================================
import json
import shutil
from pathlib import Path

# ==================================================================================
import cv2
import numpy as np
import torch

# ==================================================================================
from fluxCore.policy.classifier import Trainer

# ==================================================================================
DATA_LAB = Path(r"D:\WS\dataLab")
ASSETS_CLASSIFIER = Path("assets/dataset/classifier")
TEST_DATASET = "eNutsSplitBalTest"
IMAGE_SIZE = 64
EPOCHS = 1
VALIDATION_RATIO = 0.25
SEED = 7

CLASS_ALPHA = "alpha"
CLASS_BETA = "beta"
CLASS_GAMMA = "gamma"


def _build_fixture() -> tuple[Path, Path]:
    dataLabDir = DATA_LAB / TEST_DATASET / "screenshots" / "processed"
    dataLabDir.mkdir(parents=True, exist_ok=True)

    manifestDir = ASSETS_CLASSIFIER / TEST_DATASET
    manifestDir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(2026)

    classFiles: dict[str, list[str]] = {}
    # alpha: 8 images (varied), beta: 5 images (varied), gamma: exactly 2 identical.
    for className, count in ((CLASS_ALPHA, 8), (CLASS_BETA, 5), (CLASS_GAMMA, 2)):
        files: list[str] = []
        for i in range(count):
            name = f"{className[0]}{i:02d}.png"
            image = rng.integers(0, 256, (IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)
            cv2.imwrite(str(dataLabDir / name), image)
            files.append(name)
        classFiles[className] = sorted(files)
    # make gamma identical (no variation) like beta in class-weights fixture
    gammaImage = cv2.imread(str(dataLabDir / f"{CLASS_GAMMA[0]}00.png"), cv2.IMREAD_COLOR)
    cv2.imwrite(str(dataLabDir / f"{CLASS_GAMMA[0]}01.png"), gammaImage)

    manifest = {
        "VERSION": 1,
        "DATASET": TEST_DATASET,
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": classFiles,
    }
    manifestPath = manifestDir / "classes.json"
    manifestPath.write_text(json.dumps(manifest, indent=4), encoding="utf-8")

    return dataLabDir, manifestDir


def _cleanup(dataLabDir: Path, manifestDir: Path, checkpoint: Path | None = None) -> None:
    shutil.rmtree(dataLabDir.parent, ignore_errors=True)
    shutil.rmtree(manifestDir, ignore_errors=True)
    if checkpoint is not None and checkpoint.exists():
        checkpoint.unlink(missing_ok=True)  # type: ignore[arg-type]


# ==================================================================================
# Unit: split-before-balance invariants using _prepareTrainingData.
# ==================================================================================
def test_original_train_and_validation_disjoint():
    dataLabDir, manifestDir = _build_fixture()
    checkpoint = Path("assets/models/classifier") / f"{TEST_DATASET}.pt"
    try:
        trainer = Trainer(ASSETS_CLASSIFIER / TEST_DATASET, checkpoint, device="cpu")
        trainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            trainer._prepareTrainingData(VALIDATION_RATIO, SEED)
        )
        trainPaths = {p for p, _ in trainSamples}
        validationPaths = {p for p, _ in validationSamples}
        assert not (trainPaths & validationPaths)
        assert len(originalClassCounts) == 3
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


def test_balanced_train_and_validation_disjoint():
    dataLabDir, manifestDir = _build_fixture()
    checkpoint = Path("assets/models/classifier") / f"{TEST_DATASET}.pt"
    try:
        trainer = Trainer(ASSETS_CLASSIFIER / TEST_DATASET, checkpoint, device="cpu")
        trainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            trainer._prepareTrainingData(VALIDATION_RATIO, SEED)
        )
        trainPaths = {p for p, _ in trainSamples}
        validationPaths = {p for p, _ in validationSamples}
        balancedPaths = {p for p, _ in balancedTrainSamples}
        assert not (balancedPaths & validationPaths)
        # balanced training may duplicate original train paths
        assert not (set(balancedPaths) - trainPaths - validationPaths), "balanced introduced unknown paths"
        assert set(balancedPaths) <= trainPaths
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


def test_every_class_has_train_and_validation():
    dataLabDir, manifestDir = _build_fixture()
    checkpoint = Path("assets/models/classifier") / f"{TEST_DATASET}.pt"
    try:
        trainer = Trainer(ASSETS_CLASSIFIER / TEST_DATASET, checkpoint, device="cpu")
        trainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            trainer._prepareTrainingData(VALIDATION_RATIO, SEED)
        )
        trainByClass: dict[int, list[str]] = {}
        for p, c in trainSamples:
            trainByClass.setdefault(c, []).append(str(p))
        validationByClass: dict[int, list[str]] = {}
        for p, c in validationSamples:
            validationByClass.setdefault(c, []).append(str(p))
        for classId in range(len(originalClassCounts)):
            assert classId in trainByClass, f"class {classId} has no training sample"
            assert classId in validationByClass, f"class {classId} has no validation sample"
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


def test_class_with_two_images_splits_one_train_one_validation():
    dataLabDir, manifestDir = _build_fixture()
    checkpoint = Path("assets/models/classifier") / f"{TEST_DATASET}.pt"
    try:
        trainer = Trainer(ASSETS_CLASSIFIER / TEST_DATASET, checkpoint, device="cpu")
        trainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            trainer._prepareTrainingData(VALIDATION_RATIO, SEED)
        )
        gammaClassId = trainer._classes.index(CLASS_GAMMA)
        assert originalClassCounts[gammaClassId] == 2
        gammaTrain = [p for p, c in trainSamples if c == gammaClassId]
        gammaValidation = [p for p, c in validationSamples if c == gammaClassId]
        assert len(gammaTrain) == 1
        assert len(gammaValidation) == 1
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


# ==================================================================================
# Integration: final history entry and validation leakage.
# ==================================================================================
def test_train_final_entry_and_no_validation_leakage(tmp_path, monkeypatch):
    dataLabDir, manifestDir = _build_fixture()
    checkpoint = tmp_path / f"{TEST_DATASET}.pt"
    try:
        trainer = Trainer(ASSETS_CLASSIFIER / TEST_DATASET, checkpoint, device="cpu")

        trainSamples, validationSamples, balancedTrainSamples, originalClassCounts = (
            trainer._prepareTrainingData(VALIDATION_RATIO, SEED)
        )
        trainPaths = {str(p) for p, _ in trainSamples}
        validationPaths = {str(p) for p, _ in validationSamples}
        balancedPaths = {str(p) for p, _ in balancedTrainSamples}
        assert not (balancedPaths & validationPaths)

        history = trainer.train(epochs=EPOCHS, validationRatio=VALIDATION_RATIO, seed=SEED)

        finalEntries = [h for h in history if h.get("type") == "final"]
        assert len(finalEntries) == 1
        final = finalEntries[0]
        assert "per_class" in final
        assert "confusion_matrix" in final
        assert final["class_names"] == trainer._classes
        assert final["validation_samples"] > 0
        assert sum(d["total"] for d in final["per_class"].values()) == final["validation_samples"]
        assert final["epoch"] == float(EPOCHS)

        cm = final["confusion_matrix"]
        n = len(trainer._classes)
        assert len(cm) == n and all(len(row) == n for row in cm)

        realJCDataset = __import__("fluxCore.policy.classifier.__dataset", fromlist=["JCDataset"]).JCDataset
        captured: list[tuple[list, object]] = []

        def recordingJCDataset(samples, transform=None):
            captured.append((samples, transform))
            return realJCDataset(samples, transform=transform)

        monkeypatch.setattr("fluxCore.policy.classifier.__trainer.JCDataset", recordingJCDataset)
        trainer.train(epochs=EPOCHS, validationRatio=VALIDATION_RATIO, seed=SEED)
        validationEntry = next(s for s, t in captured if t is None)
        validationSamplePaths = {str(p) for p, _ in validationEntry}
        assert not (validationSamplePaths & balancedPaths)
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


if __name__ == "__main__":
    test_original_train_and_validation_disjoint()
    test_balanced_train_and_validation_disjoint()
    test_every_class_has_train_and_validation()
    test_class_with_two_images_splits_one_train_one_validation()
    print("split-balance unit tests passed")
