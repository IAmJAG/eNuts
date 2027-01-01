# ==================================================================================
# Dataset Builder core processing logic.
#
# This module is intentionally free of Qt dependencies so every operation can be
# exercised by automated tests using temporary directories. Paths are injectable
# through the constructor; nothing depends on the hardcoded D:/WS/dataLab layout.
#
# Processing contract (preserved across all phases):
#   * class indexes are permanent and immutable (max(existing) + 1 for new)
#   * image indexes are permanent per class (lowest available 7-digit gap)
#   * generated images are PNG, written to the manifest IMAGE_DIRECTORY
#   * manifest writes are validated before an atomic replacement
# ==================================================================================
import asyncio
import json
import os

# ==================================================================================
from asyncio import Task
from pathlib import Path
from typing import Any, Awaitable, Callable, Optional

# ==================================================================================
import jsonschema

# ==================================================================================
from PIL import Image

# ==================================================================================
from jAGFx.exceptions import WrongArgumentException

# ==================================================================================
from ..exceptions import DatasetBuilderError, ManifestError

# ==================================================================================
from .__const import (
    DATA_ROOT,
    IMAGE_KEY_FMT,
    MANIFEST_SCHEMA_PATH,
    SUPPORTED_IMAGE_EXTENSIONS,
)


class DSBuilderCore:
    def __init__(
        self, dataRoot: Path | str = DATA_ROOT,
        datasetName: str = "", manifestDir: Path | str | None = None,
    ) -> None:
        self._dataRoot: Path = Path(dataRoot)
        self._datasetName: str = str(datasetName)
        self._manifestDir: str | Path = Path("assets/dataset") if self._datasetName is None else Path(str(manifestDir)) 
        self._manifestPath: Path = Path(self._manifestDir / "manifest.json")

    # ------------------------------------------------------------------ manifest
    @classmethod
    def loadSchema(cls) -> dict[str, Any]:
        return json.loads(Path(MANIFEST_SCHEMA_PATH).read_text(encoding="utf-8"))

    @classmethod
    def validateManifest(cls, manifest: dict[str, Any]) -> None:
        if not isinstance(manifest, dict):
            raise ManifestError("Manifest must be a JSON object")

        schema = cls.loadSchema()
        try:
            jsonschema.validate(manifest, schema)

        except jsonschema.ValidationError as ex:
            raise ManifestError(f"Manifest validation failed: {ex.message}") from ex
        
        cls._validateDuplicateIndexes(manifest)

    @staticmethod
    def _validateDuplicateIndexes(manifest: dict[str, Any]) -> None:
        classes = manifest.get("CLASSES", {})
        if not isinstance(classes, dict): return        
        seen: dict[int, str] = {}
        for name, entry in classes.items():
            if not isinstance(entry, dict): continue
            idx = entry.get("index")

            if isinstance(idx, int) and not isinstance(idx, bool):
                if idx in seen:
                    raise ManifestError(
                        f"Duplicate class index {idx} for classes "
                        f"'{seen[idx]}' and '{name}'"
                    )
                seen[idx] = name
    
    # ------------------------------------------------------------- classes
    @staticmethod
    def _isValidClassName(name: str) -> bool:
        return bool(name) and all(c.isalnum() or c == "_" for c in name)
    
    async def indexClasses(self, existingClasses: dict[str, dict[str, Any]], discovered: list[str]) -> dict[str, dict[str, Any]]:        
        merged: dict[str, dict[str, Any]] = {}
        for name, entry in existingClasses.items():
            if not isinstance(entry, dict): entry = {}
            merged[name] = {
                "index": entry.get("index"),
                "images": (entry.get("images") if isinstance(entry.get("images"), dict) else {}),
                "regions": (entry.get("regions") if isinstance(entry.get("regions"), list) else []),
            }

        usedIndexes: set[int] = set()
        for name, entry in merged.items():
            idx = entry["index"]
            if isinstance(idx, int) and not isinstance(idx, bool) and idx >= 0:
                if idx in usedIndexes: raise DatasetBuilderError(f"Duplicate class index {idx} in existing manifest")
                usedIndexes.add(idx)

        for name in discovered:
            entry = merged.get(name)
            if entry is None:
                entry = {"index": None, "images": {}, "regions": []}
                merged[name] = entry

            if not isinstance(entry.get("images"), dict): entry["images"] = {}
            if not isinstance(entry.get("regions"), list): entry["regions"] = []

            if not (isinstance(entry.get("index"), int)and not isinstance(entry["index"], bool)and entry["index"] >= 0):
                nextIdx = 0
                while nextIdx in usedIndexes: nextIdx += 1
                entry["index"] = nextIdx
                usedIndexes.add(nextIdx)

        return merged

    async def discoverImages(self, sourceRoot: Path, className: str) -> list[Path]:
        classDir = sourceRoot / className
        if not classDir.is_dir(): return []
        files: list[Path] = []
        for p in classDir.iterdir():
            if p.is_file() and p.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
                files.append(p)
        files.sort(key=lambda p: (self._creationTime(p), p.name))
        return files

    @staticmethod
    def _creationTime(p: Path) -> float:
        try:
            return p.stat().st_birthtime
        except OSError:
            return 0.0

    async def planImages(self, existingImages: dict[str, str], sourceFiles: list[Path]) -> list[dict[str, Any]]:
        plan: list[dict[str, Any]] = []
        images = dict(existingImages)

        usedKeys: set[int] = set()
        for key in images:
            if isinstance(key, str) and len(key) == 7 and key.isdigit():
                usedKeys.add(int(key))

        registeredStems: set[str] = {
            Path(v).stem for v in images.values() if isinstance(v, str)
        }

        # Existing entries that match a discovered source keep their index.
        for key, destName in images.items():
            if not (isinstance(key, str) and len(key) == 7 and key.isdigit()): continue
            if not isinstance(destName, str): continue
            
            # Match against discovered files by stem.
            matched = next(
                (src for src in sourceFiles if src.stem == Path(destName).stem),
                None,
            )
            plan.append(
                {
                    "key": key,
                    "destName": destName,
                    "src": matched,
                    "isNew": matched is None,
                }
            )

        # Newly discovered images that are not yet registered.
        for src in sourceFiles:
            stem = src.stem
            if any(p.get("src") is src for p in plan): continue
            if stem in registeredStems: continue
            nextKey = 0
            while nextKey in usedKeys: nextKey += 1
            keyStr = IMAGE_KEY_FMT.format(nextKey)
            destName = f"{stem}.png"
            usedKeys.add(nextKey)
            registeredStems.add(stem)
            plan.append({"key": keyStr, "destName": destName, "src": src, "isNew": True})

        # Stable ordering: existing keys first (ascending), then new keys.
        plan.sort(key=lambda p: (0 if not p["isNew"] else 1, p["key"]))
        return plan

    # --------------------------------------------------------- annotations
    @staticmethod
    def parseAnnotation(annPath: Path) -> list[dict[str, float]]:
        """
        Parse a YOLO annotation file into a list of {x, y, w, h} regions.

        Non-empty lines must hold five numeric values:
        ``class_id x_center y_center width height``.
        Raises ValueError on malformed or non-numeric entries.
        """
        regions: list[dict[str, float]] = []
        text = annPath.read_text(encoding="utf-8")
        for lineNo, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped: continue            
            parts = stripped.split()
            if len(parts) != 5: raise ValueError(f"Malformed annotation line {lineNo} in {annPath}: {line!r}")
            try:
                x = float(parts[1])
                y = float(parts[2])
                w = float(parts[3])
                h = float(parts[4])

            except ValueError as ex:
                raise ValueError(f"Non-numeric coordinate on line {lineNo} in {annPath}: {line!r}") from ex
            
            regions.append({"x": x, "y": y, "w": w, "h": h})

        return regions

    def findAnnotation(self, sourceRoot: Path, className: str, src: Path) -> Path | None:
        """Locate the annotation file matching a source image.

        Supports ``rgn.<name>.txt``, ``rgn-<name>.txt`` and ``rgn_<name>.txt``
        matched against the original source filename including extension.
        """
        candidates = [
            src.with_name(f"rgn.{src.name}.txt"),
            src.with_name(f"rgn-{src.name}.txt"),
            src.with_name(f"rgn_{src.name}.txt"),
        ]
        for c in candidates:
            if c.is_file(): return c
        return None

    @staticmethod
    def mergeRegions(existing: list[dict[str, Any]], parsed: list[dict[str, float]]) -> list[dict[str, float]]:
        """
        Merge parsed regions into existing regions, deduplicating within a class.

        Regions are compared by their four normalized coordinates. Regions are
        never deduplicated across classes (that is the caller's responsibility).
        """
        merged: list[dict[str, float]] = [dict(r) for r in existing if isinstance(r, dict)]
        for r in parsed:
            if not any(
                isinstance(e, dict)
                and e.get("x") == r["x"]
                and e.get("y") == r["y"]
                and e.get("w") == r["w"]
                and e.get("h") == r["h"]
                for e in merged
            ):
                merged.append(dict(r))
        return merged

    def buildManifest(self, dataset: str, imageSourceRel: str, imageDirRel: str, classes: dict[str, dict[str, Any]],) -> dict[str, Any]:
        """Build the final manifest, preserving metadata and stable ordering."""
        return {
            "VERSION": 1,
            "DATASET": dataset,
            "IMAGE_DIRECTORY": imageDirRel,
            "IMAGE_SOURCE": imageSourceRel,
            "CLASSES": {k: classes[k] for k in sorted(classes)},
        }

    def writeManifestAtomically(self, manifest: dict[str, Any]) -> None:
        self.validateManifest(manifest)
        self._manifestDir.mkdir(parents=True, exist_ok=True)
        tmp = self._manifestPath.with_suffix(".json.tmp")
        try:
            tmp.write_text(json.dumps(manifest, indent=4), encoding="utf-8")
            os.replace(tmp, self._manifestPath)

        except Exception:
            try:
                if tmp.exists(): tmp.unlink()

            except OSError:
                pass
            raise

    async def loadManifest(self) -> dict[str, Any]:
        manifestPath: Path = self._manifestPath
        if not manifestPath.is_file(): return {}
        try:
            manifest = json.loads(manifestPath.read_text(encoding="utf-8"))
            return manifest
        
        except (OSError, ValueError) as ex:
            error(f"Failed to read manifest {manifestPath!s}", ex) 
            raise ManifestError("Failed to read manifest") from ex

    def resolveSourceRoot(self, imageSourceRel: str) -> Path:
        p = Path(imageSourceRel)
        if p.is_absolute(): return p
        return self._dataRoot / self._datasetName / p

    def resolveDestRoot(self, imageDirRel: str) -> Path:
        p = Path(imageDirRel)
        if p.is_absolute(): return p
        return self._dataRoot / self._datasetName / p

    async def discoverClasses(self, sourceRoot: Path) -> list[str]:        
        if not sourceRoot.is_dir(): return []
        names: list[str] = []
        for p in sourceRoot.iterdir():
            if p.is_dir() and self._isValidClassName(p.name):
                names.append(p.name)
        return names

    # ---------------------------------------------------------- orchestration
    async def generate(
        self, imageSourceRel: str, imageDirRel: str, onActivity: Callable[[str, int, float], Awaitable[int]]
    ) -> dict[str, Any]:
        async def note(message: str, msgIndx: int, progress: Optional[int]) -> int:
            try:
                if onActivity:
                    return await onActivity(message, msgIndx, progress)

            except Exception as ex:
                warning("Exception occur on activity report.", err=ex)

        
        msgIndx: int = note("Loading manifest...")
        manifest = await self.loadManifest()
        if not isinstance(manifest, dict):
            raise WrongArgumentException(eTypeName=dict.__name__, eGotName=type(manifest).__name__)        
        note("Loading manifest... done", msgIndx)
        
        imageSourceRel = manifest.get("IMAGE_SOURCE", imageSourceRel) or imageSourceRel
        imageDirRel = manifest.get("IMAGE_DIRECTORY", imageDirRel) or imageDirRel

        if not imageSourceRel or not imageDirRel: 
            raise ManifestError("Manifest missing IMAGE_SOURCE or IMAGE_DIRECTORY")

        sourceRoot = self.resolveSourceRoot(imageSourceRel)
        destRoot = self.resolveDestRoot(imageDirRel)

        msgIndex = note("Discovering classes...")
        discovered = await self.discoverClasses(sourceRoot)
        note("Discovering classes... done", msgIndx)

        msgIndex = note("Indexing classes...")
        existingClasses = manifest.get("CLASSES", {})
        if not isinstance(existingClasses, dict): existingClasses = {}        
        classes = await self.indexClasses(existingClasses, discovered)
        note("Indexing classes... done", msgIndx)

        msgIndex = note("Discover images...")
        plan: list[dict[str, Any]] = []  # {className, key, destName, src, isNew}
        for className in discovered:
            i: int = note(f"Discovering images for {className}...")
            files = await self.discoverImages(sourceRoot, className)
            entry = classes[className]
            for item in self.planImages(entry["images"], files):
                plan.append({"className": className, **item})                
            note(f"Discovering images for {className}... done", i)

        note("Discover images... done", msgIndx)

        msgIndx = note("Converting images...")
        async def move(src: Path, dest: Path) -> None:        
            with Image.open(src) as im:
                i: int  = note(f"Moving {src!s} to {dest!s}...")
                im.convert("RGB").save(dest, "PNG")
                note(f"Moving {src!s} to {dest!s}... done", i)
        note("Converting images... done", msgIndx)
    
        async def convertImageIfNeeded(src: Path, dest: Path) -> bool:
            if dest.exists(): 
                note(f"{dest!s} already exists...")
                return False
            
            dest.parent.mkdir(parents=True, exist_ok=True)
            await move(src, dest)
            return True    

        convertTasks = []
        for item in plan:
            if not item["isNew"]: continue
            src: Path = item["src"]
            dest = destRoot / item["destName"]

            task: Task = createTask(convertImageIfNeeded, src, dest)
            convertTasks.append(task)

        if convertTasks:
            results = await asyncio.gather(*convertTasks, return_exceptions=True)
            for r in results:
                if isinstance(r, Exception):
                    raise r

        # Register new image references and parse/merge annotations.
        total = len(plan)
        completed = [0]

        def progress() -> None:
            if onProgress is not None:
                try:
                    onProgress(completed[0], total)
                except Exception:
                    pass

        for item in plan:
            className: str = item["className"]
            entry = classes[className]
            src: Path | None = item["src"]

            if item["isNew"] and src is not None:
                entry["images"][item["key"]] = item["destName"]
                note(f"Processing {src.name}...")

            elif src is not None:
                note(f"Processing {src.name}...")

            dest = destRoot / item["destName"]
            if src is not None and not dest.exists():
                # Repair a missing destination for an existing reference.
                await createTask(runBlocker, self.convertImageIfNeeded, src, dest)

            if src is not None:
                annPath = self.findAnnotation(sourceRoot, className, src)
                if annPath is not None:
                    note(f"Parsing annotations for {src.name}...")
                    regions = await runBlocker(self.parseAnnotation, annPath)
                    entry["regions"] = self.mergeRegions(entry["regions"], regions)

            completed[0] += 1
            progress()

        note("Validating manifest...")
        manifest = self.buildManifest(
            self._datasetName, imageSourceRel, imageDirRel, classes
        )
        await createTask(runBlocker, self.validateManifest, manifest)

        note("Writing manifest...")
        await createTask(runBlocker, self.writeManifestAtomically, manifest)

        note("Dataset generation completed.")
        executor.shutdown(wait=False)
        return manifest
