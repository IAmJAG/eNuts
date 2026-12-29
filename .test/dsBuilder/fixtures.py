# ==================================================================================
# .test/dsBuilder/fixtures.py — temporary dataset fixtures for Dataset Builder tests.
#
# All fixtures live under a temp directory and never touch the real
# assets/dataset/lordnine tree or D:/WS/dataLab.
# ==================================================================================
import asyncio
import builtins
import json
import shutil
import sys
from pathlib import Path

# Ensure the repository src is importable when test modules are executed
# directly (``python .test/dsBuilder/test_*.py``) as well as under pytest.
_repo_src = Path(__file__).resolve().parent.parent.parent / "src"
if str(_repo_src) not in sys.path:
    sys.path.insert(0, str(_repo_src))

# Expose the real createTask as a builtin so the core module's generate()
# (which uses the built-in createTask, never importing from utilities) works
# under a plain asyncio event loop, whether run via pytest or directly.
from utilities.__asyncio import createTask as _realCreateTask  # noqa: E402

builtins.createTask = _realCreateTask


IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")


def runAsync(coro):
    """Run a coroutine under a fresh asyncio event loop."""
    return asyncio.run(coro)


class DatasetFixture:
    """Builds a temporary dataset with injectable paths."""

    def __init__(self, root: Path):
        self.root = Path(root)
        self.dataLab = self.root / "dataLab"
        self.manifestDir = self.root / "manifests"
        self.datasetName = "testds"

        # Source images live under dataLab/<dataset>/<IMAGE_SOURCE>
        self.sourceRoot = self.dataLab / self.datasetName / "source"
        # Processed images live under dataLab/<dataset>/<IMAGE_DIRECTORY>
        self.destRoot = self.dataLab / self.datasetName / "processed"

        self.manifestPath = self.manifestDir / "manifest.json"

    def create(self, manifest: dict | None = None) -> "DatasetFixture":
        self.dataLab.mkdir(parents=True, exist_ok=True)
        self.manifestDir.mkdir(parents=True, exist_ok=True)
        self.sourceRoot.mkdir(parents=True, exist_ok=True)
        self.destRoot.mkdir(parents=True, exist_ok=True)
        if manifest is None:
            manifest = self.defaultManifest()
        self.manifestPath.write_text(
            json.dumps(manifest, indent=4), encoding="utf-8"
        )
        return self

    @staticmethod
    def defaultManifest() -> dict:
        return {
            "VERSION": 1,
            "DATASET": "testds",
            "IMAGE_DIRECTORY": "processed",
            "IMAGE_SOURCE": "source",
            "CLASSES": {},
        }

    def addClassDir(self, className: str) -> Path:
        p = self.sourceRoot / className
        p.mkdir(parents=True, exist_ok=True)
        return p

    def addImage(self, className: str, fileName: str, bytes_: bytes | None = None,
                 size=(32, 32), fmt="PNG") -> Path:
        self.addClassDir(className)
        p = self.sourceRoot / className / fileName
        if bytes_ is None:
            bytes_ = self._makeImageBytes(size, fmt)
        p.write_bytes(bytes_)
        return p

    @staticmethod
    def _makeImageBytes(size=(32, 32), fmt="PNG") -> bytes:
        from PIL import Image
        import io
        im = Image.new("RGB", size, (123, 45, 67))
        buf = io.BytesIO()
        im.save(buf, fmt)
        return buf.getvalue()

    def addAnnotation(self, className: str, sourceFileName: str, lines: list[str],
                      variant: str = "dot") -> Path:
        """Add an annotation file using one of the supported naming conventions.

        variant: "dot" -> rgn.<name>.txt, "hyphen" -> rgn-<name>.txt,
        "underscore" -> rgn_<name>.txt
        """
        self.addClassDir(className)
        if variant == "dot":
            name = f"rgn.{sourceFileName}.txt"
        elif variant == "hyphen":
            name = f"rgn-{sourceFileName}.txt"
        elif variant == "underscore":
            name = f"rgn_{sourceFileName}.txt"
        else:
            raise ValueError(f"unknown variant {variant}")
        p = self.sourceRoot / className / name
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return p

    def builder(self) -> "DatasetBuilder":
        from eNuts.UI.pages.__dsBuilderCore import DatasetBuilder
        return DatasetBuilder(
            dataRoot=self.dataLab,
            datasetName=self.datasetName,
            manifestDir=self.manifestDir,
        )

    def cleanup(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


def makeFixture(tmp_path: Path) -> DatasetFixture:
    return DatasetFixture(tmp_path)
