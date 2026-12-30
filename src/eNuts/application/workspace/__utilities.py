# ==================================================================================
from __future__ import annotations

# ==================================================================================
import os

# ==================================================================================
from typing import Optional

# ==================================================================================
from PySide6.QtGui import QIcon

# ==================================================================================
from jAGFx.exceptions import WrongArgumentException
from jAGQt.widgets.sideBar import SideBarMenu, SideBarMenuItem, eSideBarMenuRole
from utilities.io import getICONPath
from utilities.module import resolveClass

# ==================================================================================
from ...types.interface.data import iMenuDefinition
from ...UI.pages import ENUTSPageBase


# ==================================================================================
def newMenu(
    lstMenu: list[str], menuDef: dict[str, iMenuDefinition], 
    menu: Optional[SideBarMenu | SideBarMenuItem] = None, level: int = 0
) -> SideBarMenuItem | SideBarMenu:
        
    def _menuEntry(_key: str) -> SideBarMenuItem:
        _mnu: iMenuDefinition = menuDef[_key]
        _mnu.key = _key

        _data: str = _mnu.encode()
        _lstMenu: list[str] = _mnu.menu

        _title: str = _mnu.title
        _role: eSideBarMenuRole = eSideBarMenuRole.Header if len(_mnu.menu) > 0 or level == 0 else eSideBarMenuRole.Leaf
        _icon: Optional[QIcon]
        
        iconPath: str = getICONPath(_mnu.icon)
        if os.path.exists(iconPath): _icon: QIcon = QIcon(iconPath)
        
        _menuItem: SideBarMenuItem = SideBarMenuItem(caption=_title, icon=_icon, role=_role, key=_key, data=_data)

        return newMenu(_lstMenu, menuDef, _menuItem, level+1)

    menu: SideBarMenu | SideBarMenuItem = SideBarMenu() if menu is None else menu        
    for key in lstMenu:
        try:
            menuItem: SideBarMenuItem = _menuEntry(key)
            menu.addItem(menuItem)

        except Exception as ex:
            error("Failed to crate menu...", ex)
            raise 

    return menu

# ==================================================================================
async def instantiatePage(entry: iMenuDefinition, parent=None) -> ENUTSPageBase:
    if entry is None:
        raise ValueError("menu definition entry is required!")

    if not isinstance(entry, iMenuDefinition):
        raise WrongArgumentException(eTypeName=iMenuDefinition.__name__, eGotName=type(entry).__name__)

    key: str = entry.key
    page: ENUTSPageBase = None
    try:
        title = entry.title
        description = entry.description
        typePath = entry.type

        cls: type[ENUTSPageBase]
        try:
            cls = resolveClass(typePath)

        except Exception as ex:
            error(
                f"resolve type={typePath!r} for key={key!r} failed: {ex}; "
                f"falling back to {ENUTSPageBase.__name__}",
                ex,
            )
            cls = ENUTSPageBase

        commandBarOn = entry.commandBar
        try:
            page = cls(
                title=title, description=description, commandBarOn=commandBarOn,
                id=key, parent=parent,
            )

        except TypeError:
            page = cls(title=title, description=description, id=key)

        verbose(f"page key={key!r} type={typePath!r} class={cls.__name__}")

    except Exception as ex:
        error(f"build page key={key!r} failed", ex)

    finally:
        return page