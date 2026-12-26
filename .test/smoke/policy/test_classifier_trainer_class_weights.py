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
TEST_DATASET = "eNutsWtsTest"
IMAGE_SIZE = 64
EPOCHS = 3

CLASS_ALPHA = "alpha"  # varied images (real signal)
CLASS_BETA = "beta"    # identical images (no variation) - the class to favor


# ==================================================================================
def _build_fixture() -> tuple[Path, Path, list[str], list[str]]:
    """Create a synthetic no-variation classifier dataset and return cleanup paths."""
    dataLabDir = DATA_LAB / TEST_DATASET / "screenshots" / "processed"
    dataLabDir.mkdir(parents=True, exist_ok=True)

    manifestDir = ASSETS_CLASSIFIER / TEST_DATASET
    manifestDir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(1234)

    alphaFiles: list[str] = []
    for i in range(8):
        name = f"a{i:02d}.png"
        image = rng.integers(0, 256, (IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)
        cv2.imwrite(str(dataLabDir / name), image)
        alphaFiles.append(name)

    # beta has NO variation: the identical image repeated under two names.
    betaImage = rng.integers(0, 256, (IMAGE_SIZE, IMAGE_SIZE, 3), dtype=np.uint8)
    betaFiles: list[str] = []
    for i in range(2):
        name = f"b{i:02d}.png"
        cv2.imwrite(str(dataLabDir / name), betaImage)
        betaFiles.append(name)

    manifest = {
        "VERSION": 1,
        "DATASET": TEST_DATASET,
        "IMAGE_DIRECTORY": "screenshots/processed",
        "CLASSES": {
            CLASS_ALPHA: sorted(alphaFiles),
            CLASS_BETA: sorted(betaFiles),
        },
    }
    manifestPath = manifestDir / "classes.json"
    manifestPath.write_text(json.dumps(manifest, indent=4), encoding="utf-8")

    return dataLabDir, manifestDir, alphaFiles, betaFiles


def _cleanup(dataLabDir: Path, manifestDir: Path, checkpoint: Path | None = None) -> None:
    shutil.rmtree(dataLabDir.parent, ignore_errors=True)
    shutil.rmtree(manifestDir, ignore_errors=True)
    if checkpoint is not None and checkpoint.exists():
        checkpoint.unlink(missing_ok=True)  # type: ignore[arg-type]


# ==================================================================================
# Unit: weight resolution (pure logic, no filesystem).
# ==================================================================================
def test_resolve_class_weights_auto_inverse_frequency():
    classes = [CLASS_ALPHA, CLASS_BETA]  # sorted order -> classId 0/1
    counts = {0: 8, 1: 2}  # alpha 8, beta 2

    weight = Trainer._resolveClassWeights(None, counts, classes, torch.device("cpu"))
    assert weight is not None
    expected = torch.tensor([0.4, 1.6], dtype=torch.float32)  # 1/8 and 1/2, mean-normalized
    assert torch.allclose(weight, expected, atol=1e-6)
    assert abs(float(weight.mean()) - 1.0) < 1e-6


def test_resolve_class_weights_list_aligned():
    classes = [CLASS_ALPHA, CLASS_BETA]
    counts = {0: 8, 1: 2}
    weight = Trainer._resolveClassWeights([2.0, 0.5], counts, classes, torch.device("cpu"))
    assert torch.allclose(weight, torch.tensor([2.0, 0.5], dtype=torch.float32))


def test_resolve_class_weights_dict_keyed_by_name():
    classes = [CLASS_ALPHA, CLASS_BETA]
    counts = {0: 8, 1: 2}
    weight = Trainer._resolveClassWeights({CLASS_BETA: 3.0}, counts, classes, torch.device("cpu"))
    assert torch.allclose(weight, torch.tensor([1.0, 3.0], dtype=torch.float32))


def test_resolve_class_weights_validation():
    classes = [CLASS_ALPHA, CLASS_BETA]
    counts = {0: 8, 1: 2}
    try:
        Trainer._resolveClassWeights([1.0], counts, classes, torch.device("cpu"))
        raise AssertionError("expected ValueError for wrong length")
    except ValueError:
        pass
    try:
        Trainer._resolveClassWeights([0.0, 1.0], counts, classes, torch.device("cpu"))
        raise AssertionError("expected ValueError for non-positive weight")
    except ValueError:
        pass


# ==================================================================================
# Integration: train() wires a weighted CrossEntropyLoss derived from
# pre-balance class frequencies.
# ==================================================================================
class _CapturedCE:
    def __init__(self, weight=None, label_smoothing=0.0):
        self.weight = weight
        self.label_smoothing = label_smoothing

    def __call__(self, logits, labels):
        return torch.tensor(0.0, requires_grad=True)


def _make_trainer(checkpoint: Path) -> Trainer:
    datasetPath = ASSETS_CLASSIFIER / TEST_DATASET
    return Trainer(datasetPath, checkpoint, device="cpu")


def test_train_wires_auto_class_weights(tmp_path, monkeypatch):
    dataLabDir, manifestDir, alphaFiles, betaFiles = _build_fixture()
    checkpoint = tmp_path / f"{TEST_DATASET}.pt"
    try:
        captured: dict[str, object] = {}

        def fake_ce(weight=None, label_smoothing=0.0):
            captured["weight"] = weight
            captured["label_smoothing"] = label_smoothing
            return _CapturedCE(weight=weight, label_smoothing=label_smoothing)

        monkeypatch.setattr(torch.nn, "CrossEntropyLoss", fake_ce)

        trainer = _make_trainer(checkpoint)
        trainer.train(epochs=EPOCHS)  # classWeights=None -> auto inverse frequency

        assert captured["weight"] is not None
        expected = torch.tensor([0.4, 1.6], dtype=torch.float32)  # alpha, beta
        assert torch.allclose(captured["weight"], expected, atol=1e-6)
        assert captured["label_smoothing"] == 0.0
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


def test_train_wires_override_class_weights_and_smoothing(tmp_path, monkeypatch):
    dataLabDir, manifestDir, alphaFiles, betaFiles = _build_fixture()
    checkpoint = tmp_path / f"{TEST_DATASET}.pt"
    try:
        captured: dict[str, object] = {}

        def fake_ce(weight=None, label_smoothing=0.0):
            captured["weight"] = weight
            captured["label_smoothing"] = label_smoothing
            return _CapturedCE(weight=weight, label_smoothing=label_smoothing)

        monkeypatch.setattr(torch.nn, "CrossEntropyLoss", fake_ce)

        trainer = _make_trainer(checkpoint)
        # Explicitly favor beta; class order is [alpha, beta].
        trainer.train(
            epochs=EPOCHS,
            classWeights={CLASS_BETA: 5.0},
            labelSmoothing=0.1,
        )

        assert captured["weight"] is not None
        expected = torch.tensor([1.0, 5.0], dtype=torch.float32)  # alpha, beta
        assert torch.allclose(captured["weight"], expected, atol=1e-6)
        assert captured["label_smoothing"] == 0.1
    finally:
        _cleanup(dataLabDir, manifestDir, checkpoint)


if __name__ == "__main__":
    # Allow running without pytest for the pure-logic tests.
    test_resolve_class_weights_auto_inverse_frequency()
    test_resolve_class_weights_list_aligned()
    test_resolve_class_weights_dict_keyed_by_name()
    test_resolve_class_weights_validation()
    print("class-weights unit tests passed")
