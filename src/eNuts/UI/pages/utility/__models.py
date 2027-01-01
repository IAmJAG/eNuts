# ====================================================================================================
import os
import sys

# ====================================================================================================
from asyncio import Task
from asyncio import sleep as asyncSleep
from asyncio import to_thread as toThread
from copy import copy
from json import load as jsonLoad
from pathlib import Path
from time import sleep as syncSleep
from types import FunctionType, ModuleType
from typing import Callable

# ====================================================================================================
from PIL.Image import Image
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QComboBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
)
from rich import inspect

# ====================================================================================================
from jAGQt.widgets.commandBar import CommandBarButton
from utilities.image import compareImage, toPNG
from utilities.math import minimumFloorDivisble
from utilities.types.typeCheck import isPathLike

# ====================================================================================================
from ..__eNutsPageBase import ENUTSPageBase
from .__const import (
    DATA_DST,
    DATA_SRC,
    IMAGE_EXTENSIONS,
    MODELS,
    PATH_DATASET,
    SET_MODEL_KEY,
    WORKING_DIR,
)
from .__dsManifest import loadManifest, saveManifest
from .__utility import discoverClassifierFiles

LEVEL_COLORS = {
    "info": QColor("#2e7d32"),  # green
    "warning": QColor("#ed6c02"),  # amber/orange
    "error": QColor("#d32f2f"),  # red
}

_GENERATION_TASKS: dict[CommandBarButton, Task] = dict[CommandBarButton, Task]()

# ====================================================================================================
def getModels(page: ENUTSPageBase) -> dict[QRadioButton, FunctionType]:    
    radioModels: dict[QRadioButton, FunctionType] = dict[QRadioButton, FunctionType]()
    for model in MODELS:
        radio: QRadioButton = QRadioButton(model)
        radio.clicked.connect(_getOnRadClicked(radio, page))
        radioModels[radio] = _getModelsFunction(model)

    return radioModels

def getDatasetCombo() -> QComboBox:
    cbo: QComboBox = QComboBox()
    os.makedirs(PATH_DATASET, exist_ok=True)        

    for path in sorted(PATH_DATASET.iterdir()):
        if path.is_dir():
            cbo.addItem(path.name, str(path))                
    return cbo

def getGenerateButton(models: dict, dataset: QComboBox, activity: QPlainTextEdit): 
    btnGenerate: QPushButton | CommandBarButton = CommandBarButton("Generate")    
    _GENERATION_TASKS[btnGenerate] = None
    btnGenerate.clicked.connect(_getOnBTNClicked(btnGenerate, models, dataset, activity))
    
    return btnGenerate

def _getOnBTNClicked(btn: QPushButton, models: dict, dataset: QComboBox, activity: QPlainTextEdit):    
    def _setControlEnabled(value: bool):
        btn.setText("Generate" if value else "Cancel")
        activity.setEnabled(value)
        dataset.setEnabled(value)        
        for rad in models.keys():
            rad.setEnabled(value)

    def _generate():
        try:
            generateTask: Task = _GENERATION_TASKS[btn]
            model: QRadioButton = [rad for rad in models.keys() if rad.isChecked()][0]

        except Exception as ex:
            error("failed to initialize models selectors")
            raise ex

        def _onTaskDone(task: Task):
            _setControlEnabled(True)

        try:
            _setControlEnabled(False)
            if generateTask and not generateTask.done():
                generateTask.cancel()
                return

            # async def _sleep(sec: float):
            #     for i in range(int(sec)):
            #         trace(f"Sleeping {i}")
            #         await asyncSleep(1)

            # # generateTask: Task = createTask(_sleep, 5)
            generateTask: Task = createTask(models[model], model.text().strip().upper(), dataset.currentData(), _getLoggers(activity))
            generateTask.add_done_callback(_onTaskDone)            
            _GENERATION_TASKS[btn] = generateTask            

        except Exception:
            raise

    def _onButtonClicked(): 
        _generate()

    return  _generate

def _getLoggers(activity: QPlainTextEdit) -> tuple[Callable[[str], None], ...]:
    activity.clear()
    async def log(msg: str, level: str = "info"):
        cursor: QTextCursor = activity.textCursor()        
        cursor.movePosition(QTextCursor.MoveOperation.End)

        if activity.document().blockCount() > 1 or activity.toPlainText():
            cursor.insertBlock()

        fmt = QTextCharFormat()
        fmt.setForeground(LEVEL_COLORS.get(level.lower(), QColor("#d4d4d4")))

        cursor.insertText(f"[{level.upper()}] {msg}", fmt)
        activity.setTextCursor(cursor)
        
    async def _error(msg: str):
        await log(msg, "error")

    async def _warning(msg: str):
        await log(msg, "warning")

    async def _info(msg: str):
        await log(msg, "info")

    return _error, _warning, _info

def _getOnRadClicked(rad: QRadioButton, page: ENUTSPageBase):
    def _onRadClicked():
        model: str = rad.text().strip().upper()        
        trace(f"Model Clicked: {model}")
        page.mainwindow.settings.setValue(SET_MODEL_KEY, model)

    return _onRadClicked

# ====================================================================================================
def _getModelsFunction(name: str) -> FunctionType:
    module: ModuleType = sys.modules[__name__]
    return getattr(module, f"_generate{name.capitalize()}", None)

# ====================================================================================================
async def _generateDetector(
    model: str, dataset: str, loggers: tuple[Callable[[str], None], ...]
): ...

# ====================================================================================================
async def _generateClassifier(model: str, dataset: str, loggers: tuple[Callable[[str], None], ...]):
    trace(f"GENERATE {model}; {dataset}")
    dataset = dataset.strip().lower()
    model = model.strip().lower()
    manifestPath: Path = Path(os.path.join(WORKING_DIR, dataset, "manifest.json"))

    async def ninfo(msg): ...
    async def nwarning(msg): ...
    async def nerror(msg): ...

    nerror, nwarning, ninfo = loggers

    await ninfo(f"Verifying manifest path... {manifestPath!s}")
    manifest: dict = await loadManifest(manifestPath)

    await ninfo(f"Discover classes and files... {DATA_SRC!s}")
    directory = await discoverClassifierFiles(Path(DATA_SRC))
    os.makedirs(DATA_DST, exist_ok=True)

    classes: dict[str, dict[str, dict[str, any]]] = manifest["CLASSES"]

    clsIndexes: list[int] = [int(c["index"]) for c in classes.values()]
    clsMaxIndex: int = max(clsIndexes)
    clsIndexGaps: list[int] = [i for i in range(clsMaxIndex) if i not in clsIndexes]

    async def _processClass(cls: str, _files: list):
        clsImages: dict[str, Image] = dict[str, Image]()
        
        fileIndexes: list[int] = [int(key) for key in manifest["CLASSES"][cls]["images"]]
        fileMaxIndex: int = max(fileIndexes)
        fileIndexGaps: list[int] = [int(i) for i in range(fileMaxIndex) if i not in fileIndexes]

        async def _processFile(_file: str | Path):            
            nonlocal fileMaxIndex, fileIndexGaps
            if isinstance(_file, str):
                if not isPathLike(_file):
                    raise ValueError("Invalid path like")

                _file: Path = Path(_file)

            _imgFile: Image = await toThread(toPNG, _file, "RGBA")

            images: dict[str, str] = manifest["CLASSES"][cls]["images"]
            imageKeys: list[str] = [key for key in images.keys()]
            for key in imageKeys:
                path: str = images[key]
                if key not in clsImages:
                    imgPath: Path = Path(os.path.join(DATA_DST, path))
                    if not imgPath.exists():
                        images.pop(key)
                        fileIndexGaps.append(int(key))                        
                        continue

                    clsImages[key] = toPNG(imgPath, "RGBA")
    
                if await toThread(compareImage, _imgFile, clsImages[key]) >= 100.0:
                    return None

            fileIndexGaps = sorted(fileIndexGaps, reverse=True)

            if len(fileIndexGaps) > 0:
                fileIndex: int = fileIndexGaps.pop()

            else:
                fileIndex: int = fileMaxIndex + 1
                fileMaxIndex = fileIndex

            fileName: str = f"{cls}_{fileIndex:07d}.png"
            images[f"{fileIndex:07d}"] = fileName
            try:                
                newFileName: str = os.path.join(DATA_DST, fileName)            
                await toThread(_imgFile.save, newFileName)
                await toThread(_file.unlink, missing_ok=True)

            except Exception as ex:
                error(f"Failed to save sample {fileName}")

        file: Path
        for file in _files:
            filePath: Path = Path(file)
            if filePath.suffix in IMAGE_EXTENSIONS:
                await ninfo(f"Processing {filePath.name}")
                await _processFile(filePath)

    
    ndx: int = -1
    for cls, files in directory.items():
        if cls not in classes:
            if len(clsIndexGaps) > 0:
                ndx = clsIndexGaps.pop()

            else:
                ndx = clsMaxIndex + 1
                clsMaxIndex = ndx

            manifest["CLASSES"][cls] = {"index": ndx, "images": {}, "regions": []}
        await ninfo(f"Processing class: {cls}")
        await _processClass(cls, files)
        
    await saveManifest(manifestPath, manifest)
