# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Dict, Optional

# ==================================================================================
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QBoxLayout, QSizePolicy, QStackedWidget, QWidget

# ==================================================================================
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.options import AnimationOptions, SideBarOptions
from jAGQt.widgets.components import ComponentBase, ObjectName
from jAGQt.widgets.page import Page
from jAGQt.widgets.sideBar import SideBar, SideBarMenu, SideBarMenuItem, eSideBarState
from utilities.io import getICONPath

# ==================================================================================
from ...types.interface.UI.windows import iENUTSWindow
from ...UI.navigation import (
    PAGE_DASHBOARD,
    buildSideBarMenu,
    pageKeyOf,
)
from ...UI.pages import buildNavigationPages

# ==================================================================================
QSPolicy = QSizePolicy.Policy
StyleBackground = Qt.WidgetAttribute.WA_StyledBackground
C_SIDEBAR_ANIMATION_TYPE: str = "jAGQt.animations.RubberBand"
C_SIDEBAR_ANIMATION_MS: int = 280
C_ON_FRAME = "ON_FRAME"

CURRENT_MENU_KEY: str  = "MENU_KEY"
# ==================================================================================

# ==================================================================================
@workflow("InitializeUI", "RegisterPages", "BuildMenu")
class WorkSpace(ComponentBase, ObjectName, QWidget):
    OBJECT_NAME = "W_WORKSPACE"
    def __init__(self,title: str = "eNuts", *args, **kwargs) -> None:        
        super().__init__(*args, **kwargs)
        self._sideBar: Optional[SideBar] = None
        self._stack: Optional[QStackedWidget] = None
        self._pages: Dict[str, Page] = {}
        self._pageIndex: Dict[str, int] = {}
        self._settings: Optional[QSettings] = None

        self._title: str = title
        self._currentPage: Page | None = None

    @property
    def settings(self) -> QSettings:
        if self._settings is None: warning("Settings not yet initialized")
        return self._settings

    def _buildSideBar(self) -> SideBar:
        try:
            verbose("ENTER")
            settings: QSettings = self.settings

            expandPath: str = getICONPath("expand.png")
            collapsePath: str = getICONPath("collapse.png")

            sideBarOptions = SideBarOptions(animation = C_SIDEBAR_ANIMATION_TYPE)
            animationOptions = AnimationOptions(name="RubberBand", durationMs=C_SIDEBAR_ANIMATION_MS)

            state: eSideBarState = settings.value("sideBarState", eSideBarState.Expanded)
            return SideBar(
                icons={
                    eSideBarState.Expanded: collapsePath,
                    eSideBarState.Collapsed: expandPath,
                }, title=self._title, initialState=state,
                options=sideBarOptions, animationOptions=animationOptions,
            )

        except Exception as ex: 
            error("FAIL", ex)

        finally:
            verbose("EXIT")

    @workflowMethod
    def InitializeUI(self) -> None:
        try: 
            verbose("ENTER")
            super().InitializeUI()
            
            parent: iENUTSWindow = self.Parent        
            if parent is not None: 
                qSettings = parent.settings
                
            if qSettings is None:
                qSettings = QSettings()
                warning("Settings invalid settings")
            
            self._settings: QSettings = qSettings
            
            sideBar: SideBar = self._buildSideBar()
            stack: QStackedWidget = QStackedWidget()
            stack.setSizePolicy(QSPolicy.Expanding, QSPolicy.Expanding)
    
            layout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.LeftToRight)
            layout.setSpacing(0)
            layout.setContentsMargins(0, 0, 0, 0)
    
            layout.addWidget(sideBar)
            layout.addWidget(stack, 1)
    
            if hasattr(self, "_layout"): self._layout = layout

            self.setLayout(layout)
    
            self._sideBar = sideBar
            self._stack = stack

        except Exception as ex: 
            error("FAIL", ex)

        finally:
            verbose("EXIT")        

    @workflowMethod
    def RegisterPages(self) -> None:
        try: 
            verbose("ENTER")
            stack = self._stack
            if stack is None: 
                warning("Stack not built")
                return

            pages = buildNavigationPages(self)
            for key, page in pages.items():                
                idx = stack.addWidget(page)
                self._pages[key] = page
                self._pageIndex[key] = idx

            key: str = self.settings.value(CURRENT_MENU_KEY, PAGE_DASHBOARD)            
            key = key if key in self._pageIndex else PAGE_DASHBOARD
            self.showPage(key)

        except Exception as ex:
            error("FAIL", ex)

        finally:
            verbose("EXIT")

    @workflowMethod
    def BuildMenu(self) -> None:
        try:
            verbose("ENTER")

            sideBar = self._sideBar            
            if sideBar is None:
                warning("SideBar not built")
                return

            menu, footer = buildSideBarMenu()
            sideBar.setContent(menu)
            sideBar.setFooter(footer)

            try:
                menu.itemClicked.connect(self._onNavItemClicked)

            except Exception as ex:
                error("connect failed", ex)

            if footer is not None:
                try:
                    footer.selectionRequested.connect(self._onNavItemClicked)

                except Exception as ex:
                    warning("connect failed", ex)
            
            key: str = self.settings.value(CURRENT_MENU_KEY, None)
            verbose(f"Found persistent Key: {key}", color="yellow")            
            if key is not None:
                item: SideBarMenuItem = self._findPersistentMenuItem(key)                
                if item is not None:
                    verbose(f"selecting key: {key}")
                    menu.selectItem(item)

            verbose("attached content+footer")

        except Exception as ex:
            error("FAIL", ex)

        finally:
            verbose("EXIT")

    def _findPersistentMenuItem(self, key: str | None) -> SideBarMenuItem | None:        
        def _findItem(_key: str, _items: list):
            for item in _items:

                pageKey: str = str(pageKeyOf(item))
                isMenu = hasattr(item, "Children")
                verbose(
                    f"Testing page key {pageKey}, {key}, {isMenu}, {type(item).__name__}",
                    color="yellow",
                )
                
                if pageKey.upper().strip() == key.upper().strip():
                    return item

                if hasattr(item, "Children") and len(item.Children) > 0:
                    _item: SideBarMenuItem = _findItem(key, list(item.Children))
                    if _item is not None:
                        return _item
            
        if key is not None:
            sbm: SideBarMenu = self.SideBar.Content
            return _findItem(key, sbm.Items)
                
        return None

    def _onNavItemClicked(self, item: object) -> None:
        key = pageKeyOf(item)
        if key is None:
            if isinstance(item, SideBarMenuItem):
                trace(f"nav skip caption={item.Caption!r} (no pageKey)")

            return

        self.settings.setValue(CURRENT_MENU_KEY, key)
        self.showPage(key)

    def showPage(self, key: str) -> bool:        
        stack = self._stack
        index = self._pageIndex.get(key, None)

        if stack is None or index is None:
            warning(f"unknown page key={key!r}")
            return False

        page: Page = self._currentPage
        if page is not None and hasattr(page, "deactivate"): page.deactivate()

        stack.setCurrentIndex(index)
        page: Page = self._pages.get(key, None)
        if page is not None and hasattr(page, "activate"): page.activate()
        self._currentPage = page

        title = page.Title if page is not None else key
        debug(f"Page changed key={key!r} title={title!r} index={index}")
        return True

    @property
    def SideBar(self) -> SideBar:
        return self._sideBar

    @property
    def Stack(self) -> QStackedWidget:
        return self._stack

    @property
    def Pages(self) -> Dict[str, Page]:
        return dict(self._pages)
