# ====================================================================================================
from asyncio import to_thread as toThread
from json import dump as jsonDump
from json import load as jsonLoad
from pathlib import Path

# ====================================================================================================
from utilities.types.typeCheck import isPathLike

# ====================================================================================================
_SCHEMA_VERSION: int = 1
# ====================================================================================================

# ====================================================================================================
async def loadManifest(manifestPath: Path | str): 
    if isinstance(manifestPath, str): 
        if not isPathLike(manifestPath):
            raise ValueError("Invalid path, expected a path like or Path")

        manifestPath: Path = Path(manifestPath)

    if not manifestPath.exists():
        return {
            "VERSION": _SCHEMA_VERSION,
            "DATASET": "lordnine",
            "IMAGE_DIRECTORY": "processed",
            "IMAGE_SOURCE": "new",
            "CLASSES": {"undefined": {"index": 0, "images": {}, "regions": []}},
        }

    return await toThread(_readJSON, manifestPath)

async def saveManifest(
    manifestPath: Path | str,
    update: dict,
):
    toThread(_writeJSON, manifestPath, update)
    return update

def _writeJSON(manifestPath: Path, data: dict):
    manifestPath.parent.mkdir(parents=True, exist_ok=True)
    with manifestPath.open("w", encoding="utf-8") as file:
        jsonDump(data, file, indent=4)

def _readJSON(path: Path):
    with open(path) as file:
        return jsonLoad(file)