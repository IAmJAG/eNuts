# ==================================================================================
import asyncio
import json
import os
import shutil

# ==================================================================================
from asyncio import Task
from pathlib import Path

# ==================================================================================
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QPushButton,
    QRadioButton,
    QSizePolicy,
)

# ==================================================================================
from jAGFx.logging import error, trace
from jAGFx.workflow import workflowMethod
from jAGQt.types.interface.widgets.commandBar import iCommandBarButton
from jAGQt.widgets.commandBar import CommandBarButton
from jAGQt.widgets.page import Page
from utilities import createTask

# ==================================================================================
ICON_TYPE = QIcon | QPixmap | str


class DsBuilder(Page):
    def __init__(
        self, title: str, description: str = "",
        icon: ICON_TYPE | None = None, commandBarOn: bool = False,
        id: str | None = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

    # ==============================================================================
    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        self.Layout.setDirection(QBoxLayout.Direction.TopToBottom)
        self.Layout.setSpacing(8)
        self.Layout.setContentsMargins(8, 16, 8, 16)

        group: QGroupBox = QGroupBox("Models")
        groupLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        groupLayout.setContentsMargins(4, 0, 0, 0)
        groupLayout.setSpacing(8)

        rbClassifier: QRadioButton = QRadioButton("Screen Classifier")
        rbDetector: QRadioButton = QRadioButton("Image detector")
        rbClassifier.setChecked(True)

        groupLayout.addWidget(rbClassifier)
        groupLayout.addWidget(rbDetector)
        groupLayout.addStretch()
        group.setLayout(groupLayout)

        frame: QFrame = QFrame()
        frame.setFixedHeight(60)
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        frameLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        frameLayout.setContentsMargins(0, 0, 0, 0)
        frameLayout.setSpacing(4)
        frameLayout.addWidget(group)
        frame.setLayout(frameLayout)

        # --- Dataset folder combo ---------------------------------------------
        dsDirectory: Path = Path("assets/dataset")
        os.makedirs(dsDirectory, exist_ok=True)

        cboDataset: QComboBox = QComboBox()
        for path in sorted(dsDirectory.iterdir()):
            if path.is_dir():
                cboDataset.addItem(path.name, str(path))

        dsLayout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        dsLayout.setContentsMargins(0, 0, 0, 0)
        dsLayout.setSpacing(5)

        dsLayout.addWidget(QLabel("Dataset: "))
        dsLayout.addWidget(cboDataset)
        dsLayout.addStretch()

        dsFrame: QFrame = QFrame()
        dsFrame.setFixedHeight(30)
        dsFrame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        dsFrame.setLayout(dsLayout)

        btnGenerate: QPushButton | CommandBarButton = CommandBarButton("Generate")        

        def _generate():
            def _afterGenerate(task: Task):
                btnGenerate.setEnabled(True)
                
            async def _generate(_model: str):
                loop = asyncio.get_running_loop()
                if _model == "classifier":
                    try:                        
                        await self._generateClassifier(cboDataset.currentData())
                        
                        trace("Classifier dataset generation complete")

                    except Exception as ex:
                        error(f"Classifier dataset generation failed: {ex}")

                elif _model == "detector":
                    raise NotImplementedError("Detector dataset generation is not implemented")
                
                else:
                    raise ValueError(f"Unsupported model: {_model}")

            model: str = "classifier" if rbClassifier.isChecked() else "detector"

            btnGenerate.setEnabled(False)
            task: Task = createTask(_generate, model)
            task.add_done_callback(_afterGenerate)

        btnGenerate.clicked.connect(_generate)

        self.addWidget(frame)
        self.addWidget(dsFrame)
        self.addSpacer()

        self.addCommand(btnGenerate, "base")
        self.addCommandStretch()

    @staticmethod
    def _parseYoloAnnotation(annPath: Path) -> list[dict]:
        regions: list[dict] = []
        text = annPath.read_text(encoding="utf-8")
        for lineNo, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split()
            if len(parts) != 5:
                raise ValueError(
                    f"Malformed annotation line {lineNo} in {annPath}: {line!r}"
                )
            try:
                x = float(parts[1])
                y = float(parts[2])
                w = float(parts[3])
                h = float(parts[4])
            except ValueError as ex:
                raise ValueError(
                    f"Malformed annotation line {lineNo} in {annPath}: {line!r}"
                ) from ex
            regions.append({"x": x, "y": y, "w": w, "h": h})
        return regions

        # ==============================================================================
    async def _generateClassifier(self, datasetPath: str) -> None:        
        extensions = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
        dataRoot = Path("D:/WS/dataLab")

        dataset = Path(datasetPath).name if datasetPath else None
        if not dataset: raise ValueError("No dataset selected")
        srcClassifiers = dataRoot / dataset / "screenshots" / "classifier"
        if not srcClassifiers.is_dir(): raise FileNotFoundError(srcClassifiers)

        processed = dataRoot / dataset / "screenshots" / "processed"
        processed.mkdir(parents=True, exist_ok=True)

        classToFiles: dict[str, list[Path]] = {}
        for classDir in sorted(p for p in srcClassifiers.iterdir() if p.is_dir()):
            files = sorted(
                p for p in classDir.rglob("*")
                if p.is_file() and p.suffix.lower() in extensions
            )
            if files:
                classToFiles[classDir.name] = files
        
        moved: list[tuple[Path, Path]] = []
        classToNames: dict[str, list[str]] = {}
        classToRegions: dict[str, list[dict]] = {}
        try:
            for className, files in classToFiles.items():
                names: list[str] = []
                regions: list[dict] = []
                seq = 1
                for src in files:
                    suffix = src.suffix
                    # Rename image to <class name>_<sequence><suffix>, avoiding collisions.
                    while True:
                        destName = f"{className}_{seq:03d}{suffix}"
                        dest = processed / destName
                        if not dest.exists():
                            break
                        seq += 1
                    shutil.move(str(src), str(dest))
                    moved.append((src, dest))
                    # locate annotation: rgn<sep><image stem>.txt, sep in {_, -, ''}
                    image_stem = src.stem
                    annSrc = None
                    for sep in ("", "_", "-"):
                        cand = src.with_name(f"rgn{sep}{image_stem}.txt")
                        if cand.is_file():
                            annSrc = cand
                            break
                    if annSrc is not None:
                        regions.extend(self._parseYoloAnnotation(annSrc))
                        annDest = processed / (Path(destName).stem + ".txt")
                        if annDest.exists():
                            i = 1
                            while (processed / f"{Path(destName).stem}_{i:03d}.txt").exists():
                                i += 1
                            annDest = processed / f"{Path(destName).stem}_{i:03d}.txt"
                        shutil.move(str(annSrc), str(annDest))
                        moved.append((annSrc, annDest))
                    names.append(destName)
                    seq += 1
                classToNames[className] = sorted(set(names))
                classToRegions[className] = regions
            
            manifestDir = Path("assets/dataset") / dataset
            manifestDir.mkdir(parents=True, exist_ok=True)
            manifestPath = manifestDir / "manifest.json"
            
            existing = {}

            if manifestPath.is_file():
                existing = json.loads(manifestPath.read_text(encoding="utf-8"))
                if existing.get("DATASET") not in (None, dataset):
                    raise ValueError("Manifest belongs to another dataset")
            mergedClasses = dict(existing.get("CLASSES", {})) if isinstance(existing, dict) else {}
            # Preserve existing class indexes; track used indexes for uniqueness.
            usedIndexes: set[int] = set()
            for cn, entry in mergedClasses.items():
                if isinstance(entry, dict) and isinstance(entry.get("index"), int) and entry["index"] >= 0:
                    usedIndexes.add(entry["index"])
            for cn, names in classToNames.items():
                entry = mergedClasses.get(cn)
                if not isinstance(entry, dict):
                    entry = {"images": {}, "regions": []}
                    mergedClasses[cn] = entry
                # Assign a permanent index only on first registration.
                if not isinstance(entry.get("index"), int) or entry["index"] < 0:
                    nextIndex = 0
                    while nextIndex in usedIndexes:
                        nextIndex += 1
                    entry["index"] = nextIndex
                    usedIndexes.add(nextIndex)
                images = entry.get("images")
                if not isinstance(images, dict):
                    images = {}
                    entry["images"] = images
                manifestRegions = entry.setdefault("regions", [])
                for n in names:
                    if n not in images.values():
                        existingKeys = [int(k) for k in images.keys() if str(k).isdigit()]
                        nextKey = (max(existingKeys) + 1) if existingKeys else len(images)
                        images[f"{nextKey:07d}"] = n
                for r in classToRegions.get(cn, []):
                    if not any(
                        isinstance(existingR, dict)
                        and existingR.get("x") == r["x"]
                        and existingR.get("y") == r["y"]
                        and existingR.get("w") == r["w"]
                        and existingR.get("h") == r["h"]
                        for existingR in manifestRegions
                    ):
                        manifestRegions.append(r)
                entry["images"] = {k: images[k] for k in sorted(images)}

            # Backfill any legacy class entry that lacks a valid permanent index.
            for cn, entry in mergedClasses.items():
                if not isinstance(entry, dict):
                    continue
                if not (isinstance(entry.get("index"), int) and entry["index"] >= 0):
                    nextIndex = 0
                    while nextIndex in usedIndexes:
                        nextIndex += 1
                    entry["index"] = nextIndex
                    usedIndexes.add(nextIndex)
                if not isinstance(entry.get("images"), dict):
                    entry["images"] = {}
                entry.setdefault("regions", [])

            manifest = {
                "VERSION": 1,
                "DATASET": dataset,
                "IMAGE_DIRECTORY": "screenshots/processed",
                "CLASSES": {k: mergedClasses[k] for k in sorted(mergedClasses)},
            }
            tmp = manifestPath.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(manifest, indent=4), encoding="utf-8")
            os.replace(tmp, manifestPath)
            trace(f"Dataset={dataset} classes={len(classToNames)} images={len(moved)} manifest={manifestPath}")

        except Exception:
            for src, dest in moved:
                try:
                    if dest.exists() and not src.exists():
                        shutil.move(str(dest), str(src))

                except Exception:
                    pass
            raise
