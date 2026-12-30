# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional

# ====================================================================================================
from jAGFx.serializer import Serializable
from jAGFx.singleton import SingletonC

# ====================================================================================================
from ..types.interface.data import iENUTSMenu, iMenuDefinition
from .__menuDefinition import MenuDefinition


# ====================================================================================================
@SingletonC
class ENUTSMenu(Serializable, iENUTSMenu): 
    def __init__(self, default: Optional[iMenuDefinition] = None):
        super().__init__()
        self._pages: dict[str, iMenuDefinition] = dict[str, iMenuDefinition]()
        self._contents: list[str] = list[str]()
        self._footer: list[str] = list[str]()
        self._icons: list[str] = list[str]()
        self.Properties.extend(["pages", "contents", "footer", "icons"])

        defaultPage: iMenuDefinition = MenuDefinition(
            title="title", description="Overview and status",
            icon="blankPage.png", commandBar=False, type="jAGQt.widgets.page.Page"            
        )
        self._pages.update({"DEFAULT_PAGE": defaultPage})

    @property
    def pages(self) -> dict[str, iMenuDefinition]:
        return self._pages

    @property
    def contents(self) -> list[str]:
        return self._contents

    @property
    def footer(self) -> list[str]:
        return self._footer

    @property
    def icons(self) -> list[str]:
        return self._icons
    