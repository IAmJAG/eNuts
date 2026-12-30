# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional, Type

# ==========================================================================================
from jAGFx.serializer import Serializable

# ==========================================================================================
from ..types.interface.data import iMenuDefinition


# ==========================================================================================
class MenuDefinition(iMenuDefinition, Serializable):
    def __init__(
        self, title: Optional[str] = None, description: Optional[str] = None,
        icon: Optional[str] = None, type: Optional[str] = None,
        commandBar: Optional[bool] = None, menu: Optional[str] = None,
        key: Optional[str] = None
    ):
        super().__init__()
        self._title: str = title
        self._description: str = description
        self._icon: str = icon
        self._type: Optional[type] = type
        self._commandBar = commandBar
        self._menu: list[str] = list[str]() if menu is None else menu
        self._key: str = key
        self.Properties.extend(["title", "description", "icon", "type", "commandBar", "menu", "key"])

    @property
    def menu(self) -> list[str]:
        return self._menu
    
    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        self._title = value

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value

    @property
    def icon(self) -> str:
        return self._icon

    @icon.setter
    def icon(self, value: str):
        self._icon = value

    @property
    def type(self) -> Type:
        return self._type

    @type.setter
    def type(self, value: Type):
        self._type = value

    @property
    def commandBar(self) -> bool:
        return self._commandBar

    @commandBar.setter
    def commandBar(self, value: bool):
        self._commandBar = value

    @property
    def key(self) -> str:
        return self._key

    @key.setter
    def key(self, value: str):
        self._key = value