# ====================================================================================================
from pathlib import Path

from rich import inspect

# ====================================================================================================
from utilities.io import discoverFiles, flattenDirectory


# ====================================================================================================
async def discoverClassifierFiles(src: Path) -> dict:
    directory: dict = await discoverFiles(src)

    classes: dict[str, list[str]] = dict[str, list[str]]()
    undefined: list[str] = list[str]()
    for item in directory["children"]:
        if isinstance(item, dict):
            classes[item["name"]] = await flattenDirectory(item)
            continue
        
        undefined.append(item)        

    if len(undefined) > 0:
        classes["undefined"] = undefined

    return classes
