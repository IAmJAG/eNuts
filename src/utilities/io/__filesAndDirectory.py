# ====================================================================================================
import asyncio
import os

# ====================================================================================================
from asyncio import gather
from asyncio import to_thread as toThread
from json import load as jsonLoad
from json import loads as jsonLoads
from pathlib import Path
from typing import Callable, overload

import jsonschema

# ====================================================================================================
from ..types.typeCheck import isPathLike


# ====================================================================================================
@overload
async def discoverFiles(src: Path) -> dict: ...
@overload
async def discoverFiles(src: str) -> dict: ...

async def discoverFiles(src: Path | str) -> dict:
    if isinstance(src, str):
        if not isPathLike(src):
            raise TypeError("src is expected to be a path like string or a Path")

        src: Path = Path(src)
    
    path: Path = src.resolve()

    if path.is_file():
        return {
            "name": path.name,
            "type": "file",
            "path": str(path),
        }

    if not path.is_dir():
        return {
            "name": path.name,
            "type": "unknown",
            "path": str(path),
        }

    entries = [entry for entry in path.iterdir()]
    children = await asyncio.gather(*(discoverFiles(entry) for entry in entries))

    return {
        "name": path.name,
        "type": "directory",
        "path": str(path),
        "children": children,
    }

def validateDirectory(directory: dict) -> bool:
    try:
        schemaPath: Path = Path("assets/schema/windowsDirectory.json").resolve()
        directorySchema: dict = jsonLoads(schemaPath.read_text())
        jsonschema.validate(instance=directory, schema=directorySchema)

    except Exception as ex:
        error("Invalid directory structure.")
        raise ex

@overload
def flattenDirectory(path: Path): ...
@overload
def flattenDirectory(path: dict): ...
@overload
def flattenDirectory(path: str): ...

async def flattenDirectory(target: dict | Path | str) -> list[str]:
    if isinstance(target, str):
        if not target or not isPathLike(target):
            raise TypeError("path is expected to be a path-like string or a Path")
        target = Path(target)

    tree: dict = target
    if isinstance(tree, Path): tree = await discoverFiles(target)

    nodeType = tree.get("type")
    if nodeType == "file":
        return [tree["path"]]
    
    if nodeType == "directory":
        files: list[str] = []
        for child in tree.get("children", []): files.extend(await flattenDirectory(child))
        return files

    return []
