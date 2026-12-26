# ==================================================================================
from __future__ import annotations

# ==================================================================================
from importlib import import_module
from typing import Any, Dict, Type

# ==================================================================================
from jAGQt.widgets.page import Page

# ==================================================================================
from .__pageKeys import (
    PAGE_DASHBOARD,
    PAGE_DS_BUILDER,
    PAGE_KG_RECORDER,
    PAGE_SETTINGS,
    PAGE_TOOLS,
    PAGE_TRAINING,
)

# ==================================================================================
C_DEFAULT_PAGE_TYPE: str = "jAGQt.widgets.page.Page"

PAGE_AND_MENU: dict[str, dict[str, Any]] = {
    "CONTENT": {
        PAGE_DASHBOARD: {
            "title": "Dashboard",
            "description": "Overview and status",
            "icon": "dashboard.png",
            "type": "jAGQt.widgets.page.Page",
            "commandBar": True,
        },
        PAGE_TOOLS: {
            "title": "Tools",
            "description": "Dataset gathering tools",
            "icon": "tools.png",
            "type": "jAGQt.widgets.page.Page",
            "MENU": {
                PAGE_KG_RECORDER: {
                    "title": "K&G Recorder",
                    "description": "Keyboard and Gesture Recorder",
                    "icon": "KGRecorder.png",
                    "type": "eNuts.UI.pages.KGRecorder",
                    "commandBar": True,
                },
                PAGE_TRAINING: {
                    "title": "Training",
                    "description": "Video/Image Training",
                    "icon": "annotation.png",
                    "type": "eNuts.UI.pages.Training",
                    "commandBar": True,
                },
                PAGE_DS_BUILDER: {
                    "title": "DS Builder",
                    "description": "Dataset Builder",
                    "icon": "annotation.png",
                    "type": "eNuts.UI.pages.DsBuilder",
                    "commandBar": True,
                },
            },
        },
    },
    "FOOTER": {
        PAGE_SETTINGS: {
            "title": "Settings",
            "description": "System settings",
            "icon": "settings.png",
            "type": "jAGQt.widgets.page.Page",
        },
    },
}

def resolvePageClass(typePath: str) -> type[Page]:
    path = (typePath or "").strip() or C_DEFAULT_PAGE_TYPE
    if "." not in path:
        raise ValueError(
            f"page type must be a full namespace (module.Class), got {path!r}"
        )

    modulePath, _, className = path.rpartition(".")
    module = import_module(modulePath)
    cls = getattr(module, className, None)

    if cls is None:
        raise AttributeError(f"module {modulePath!r} has no attribute {className!r}.")
    
    if not isinstance(cls, type):
        raise TypeError(f"page type {path!r} is not a class.")
    
    return cls

# ==================================================================================
def buildBlankPage(key: str, title: str, description: str = "") -> Page:
    page = Page(title=title, description=description, id=key)
    verbose(f"blank page key={key!r} title={title!r}")
    return page

# ==================================================================================
def _flattenEntries(section: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    out: list[tuple[str, dict[str, Any]]] = []
    for pageId, entry in section.items():
        if not isinstance(entry, dict): continue
        out.append((pageId, entry))
        nested = entry.get("MENU")
        if isinstance(nested, dict):
            out.extend(_flattenEntries(nested))
    return out

# ==================================================================================
def instantiatePage(pageId: str, entry: dict[str, Any], parent = None) -> Page:
    page: Page = None
    try:
        title = str(entry.get("title") or pageId)
        description = str(entry.get("description") or "")
        typePath = str(entry.get("type") or C_DEFAULT_PAGE_TYPE)
        
        try:
            cls = resolvePageClass(typePath)

        except Exception as ex:
            error(
                f"resolve type={typePath!r} for key={pageId!r} failed: {ex}; "
                f"falling back to {C_DEFAULT_PAGE_TYPE}", ex
            )        
            cls = Page

        commandBarOn = bool(entry.get("commandBar", False))
        try:
            page = cls(
                title = title, description = description,
                commandBarOn = commandBarOn, id = pageId,
                parent = parent
            )

        except TypeError:
            page = cls(title=title, description=description, id=pageId)

        verbose(f"page key={pageId!r} type={typePath!r} class={cls.__name__}")

    except Exception as ex:
        error(f"build page key={pageId!r} failed", ex)

    finally:
        return page

def buildNavigationPages(parent: None) -> dict[str, Page]:
    pages: dict[str, Page] = {}
    for sectionName in ("CONTENT", "FOOTER"):
        section = PAGE_AND_MENU.get(sectionName) or {}
        for pageId, entry in _flattenEntries(section):
            if pageId in pages: continue
            pages[pageId] = instantiatePage(pageId, entry, parent)
    
    return pages