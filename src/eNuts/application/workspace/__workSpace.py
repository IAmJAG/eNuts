# ==================================================================================
from __future__ import annotations

# ==================================================================================
import os

# ==================================================================================
from asyncio import Task
from asyncio import to_thread as asyncToThread
from typing import Optional

# ==================================================================================
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QBoxLayout, QStackedWidget, QWidget

# ==================================================================================
from jAGFx.exceptions import WrongArgumentException
from jAGFx.serializer import jsonDecode
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.options import AnimationOptions, SideBarOptions
from jAGQt.widgets.components import ComponentBase, ObjectName
from jAGQt.widgets.page import Page
from jAGQt.widgets.sideBar import (
    SideBar,
    SideBarMenu,
    SideBarMenuItem,
    eSideBarState,
)
from utilities.types.qt import POLICY

# ==================================================================================
from ...configuration import eNutsConfiguration
from ...data import ENUTSMenu
from ...types.interface.application import iShell
from ...types.interface.configuration import iENUTSConfiguration
from ...types.interface.data import iENUTSMenu, iMenuDefinition
from ...types.interface.UI.windows import iENUTSWindow
from ...UI.navigation import (
    PAGE_DASHBOARD,
    pageKeyOf,
)
from ...UI.pages import ENUTSPageBase, buildNavigationPages
from .__utilities import instantiatePage, newMenu

# ==================================================================================
StyleBackground = Qt.WidgetAttribute.WA_StyledBackground
C_SIDEBAR_ANIMATION_TYPE: str = "jAGQt.animations.RubberBand"
C_SIDEBAR_ANIMATION_MS: int = 280
C_ON_FRAME = "ON_FRAME"

ENUTS_MENU_PATH: str = "assets/menu/enuts.json"
MENU_DATA_KEY: str = "MENU_DATA"
# ==================================================================================


# ==================================================================================
@workflow("initializeUI", "_buildSideBar")
class WorkSpace(ComponentBase, ObjectName, QWidget):
    OBJECT_NAME = "W_WORKSPACE"
    def __init__(self, title: str = "eNuts", *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._stack: Optional[QStackedWidget] = None
        self._pages: dict[str, Page] = {}
        self._pageIndex: dict[str, int] = {}

        self._title: str = title
        self._currentPage: Page | None = None
        self._currentMenu: str = None

        self._showPageTask: Task = None

    @property
    def settings(self) -> QSettings:
        parent: iShell = self.Parent
        if not parent or not parent.settings:
            warning("Settings not yet initialized")
            return None
        
        return parent.settings

    @property
    def config(self) -> iENUTSConfiguration:
        parent: iShell = self.Parent
        return parent.config or eNutsConfiguration()

    @workflowMethod
    def _buildSideBar(self):
        try:
            verbose("ENTER")
            settings: QSettings = self.settings
            cfg: iENUTSConfiguration = self.config

            menuDef: iENUTSMenu = ENUTSMenu()
            menuDef.decode(cfg.menuPath)

            sideBarOptions = SideBarOptions(animation=C_SIDEBAR_ANIMATION_TYPE)
            animationOptions = AnimationOptions(name="RubberBand", durationMs=C_SIDEBAR_ANIMATION_MS)

            state: eSideBarState = settings.value("sideBarState", eSideBarState.Expanded)
            sideBar: SideBar = SideBar(
                icons={
                    eSideBarState.Expanded: f"{menuDef.icons[0]}",
                    eSideBarState.Collapsed: f"{menuDef.icons[1]}",
                },
                title=self._title,
                initialState=state,
                options=sideBarOptions,
                animationOptions=animationOptions,
            )            
            self.Layout.addWidget(sideBar)

            menu: SideBarMenu = newMenu(menuDef.contents, menuDef.pages)   
            menu.itemClicked.connect(self._onNavItemClicked)
            sideBar.setContent(menu)

            stack: QStackedWidget = QStackedWidget()
            stack.setSizePolicy(POLICY.Expanding, POLICY.Expanding)
            self.Layout.addWidget(stack, 1)

            self._sideBar = sideBar
            self._stack = stack

        except Exception as ex:
            error("FAIL", ex)

        finally:
            verbose("EXIT")

    @workflowMethod
    def initializeUI(self) -> None:
        try:
            verbose("ENTER")
            layout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
            layout.setSpacing(0)
            layout.setContentsMargins(0, 0, 0, 0)
            self.setLayout(layout)

        except Exception as ex:
            error("FAIL", ex)

        finally:
            verbose("EXIT")
    
    def _onNavItemClicked(self, item: SideBarMenuItem) -> None:        
        data: iMenuDefinition = jsonDecode(item.data)
        self.settings.setValue(MENU_DATA_KEY, data)        

        task: Task = self._showPageTask

        try:
            if task is not None and not task.done():
                task.cancel()

            task = createTask(self.showPage, data)            
            self._showPageTask = task

        except Exception as ex:
            error("Failed menu clicked", ex)
            raise ex

    async def _activatePage(self, page: ENUTSPageBase):
        page.activate()

    async def _deactivatePage(self, page: ENUTSPageBase):
        page.deactivate()

    async def showPage(self, data: iMenuDefinition) -> bool:
        stack = self._stack
        
        if stack is None:
            raise ValueError("Stack not defined yet!!!")

        if data is None or not isinstance(data, iMenuDefinition):
            raise WrongArgumentException(eTypeName=iMenuDefinition.__name__, eGotName=type(data).__name__)

        page: ENUTSPageBase = stack.currentWidget()
        if page is not None and isinstance(page, ENUTSPageBase): 
            await self._deactivatePage(page)

        key: str = data.key
        index = self._pageIndex.get(key, None)
        if index is None:
            try:
                page = await instantiatePage(data)
                index = stack.addWidget(page)
                self._pageIndex[key] = index
            except Exception as ex:
                error("Failed initialize page", ex)
                raise 

        try: 
            stack.setCurrentIndex(index)
            page = stack.currentWidget()        
            if isinstance(page, ENUTSPageBase): 
                await self._activatePage(page)

            title = page.Title if page is not None else key
            trace(f"Page changed key={key!r} title={title!r} index={index}")
            return True
        except Exception as ex:
            error("Failed page changed", ex)
            raise

    @property
    def SideBar(self) -> SideBar:
        return self._sideBar

    @property
    def Stack(self) -> QStackedWidget:
        return self._stack

    @property
    def Pages(self) -> dict[str, Page]:
        return dict(self._pages)
