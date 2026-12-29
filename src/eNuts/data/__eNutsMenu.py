# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional

# ====================================================================================================
from jAGFx.serializer import Serializable
from jAGFx.singleton import SingletonC

# ====================================================================================================
from ..types.interface.data import iENUTSMenu, iMenuDiffinition
from .__menuDeffinition import MenuDefinition

# {
#     "pages": {
#         "DEFAULT_PAGE": {
#             "title": "<page>",
#             "description": "Overview and status",
#             "icon": "blankPage.png",
#             "commandBar": true,
#             "type": "jAGQt.widgets.page.Page",
#         },
#         "DASHBOARD": {
#             "title": "Dashboard",
#             "description": "Overview and status",
#             "icon": "dashboard.png",
#             "commandBar": true,
#             "type": "jAGQt.widgets.page.Page",
#         },
#         "RECORDER": {
#             "title": "K&G Recorder",
#             "description": "Keyboard and Gesture Recorder",
#             "icon": "KGRecorder.png",
#             "commandBar": true,
#             "type": "eNuts.UI.pages.KGRecorder",
#         },
#         "TRAINING": {
#             "title": "Training",
#             "description": "Video/Image Training",
#             "icon": "annotation.png",
#             "commandBar": true,
#             "type": "eNuts.UI.pages.Training",
#         },
#         "DS_BUILDER": {
#             "title": "DS Builder",
#             "description": "Dataset Builder",
#             "icon": "builder.png",
#             "commandBar": true,
#             "type": "eNuts.UI.pages.DSBuilder",
#         },
#         "TOOLS": {
#             "title": "Tools",
#             "description": "Dataset gathering tools",
#             "icon": "tools.png",
#             "type": "jAGQt.widgets.page.Page",
#             "MENU": ["DASHBOARD", "RECORDER", "TRAINING", "DS_BUILDER"],
#         },
#         "SETTINGS": {
#             "title": "Settings",
#             "description": "System settings",
#             "icon": "settings.png",
#             "commandBar": false,
#             "type": "jAGQt.widgets.page.Page",
#             "MENU": [],
#         },
#     },
#     "contents": ["DASHBOARD", "TOOLS"],
#     "footer": ["SETTINGS"],
#     "icons": {"expanded": "expand.png", "collapse": "collapse.png"},
# }

# ====================================================================================================
@SingletonC
class ENUTSMenu(Serializable, iENUTSMenu): 
    def __init__(self, default: Optional[iMenuDiffinition] = None):
        super().__init__()
        self._pages: dict[str, iMenuDiffinition] = dict[str, iMenuDiffinition]()
        self._contents: list[str] = list[str]()
        self._footer: list[str] = list[str]()
        self._icons: list[str] = list[str]()
        self.Properties.extend(["pages", "contents", "footer", "icons"])

        defaultPage: iMenuDiffinition = MenuDefinition(
            title="title", description="Overview and status",
            icon="blankPage.png", commandBar=False, type="jAGQt.widgets.page.Page"            
        )
        self._pages.update({"DEFAULT_PAGE": defaultPage})

    @property
    def pages(self) -> dict[str, iMenuDiffinition]:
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
    