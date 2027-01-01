# ==================================================================================
from __future__ import annotations

# ==================================================================================
from PySide6.QtCore import QSettings
from PySide6.QtGui import QIcon, QPixmap

# ==================================================================================
from jAGFx.workflow import workflowMethod
from jAGQt.widgets import CanvasBase, GLCanvas
from jAGQt.widgets.page import Page

from ...types.interface.application import iShell

# ==================================================================================
from ...types.interface.configuration import iENUTSConfiguration


# ==================================================================================
class ENUTSPageBase(Page):
    def __init__(
        self, title: str, description: str,
        icon: QIcon | QPixmap | str | None = None,
        commandBarOn: bool = False, id: str | None = None, *args, **kwargs
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

    @workflowMethod
    def initializeUI(self, view: type[CanvasBase] = GLCanvas) -> None:
        super().initializeUI()

    def deactivate(self): ...    

    def activate(self): ...
        
    @property
    def settings(self) -> QSettings:
        mainWindow: iShell = self.mainwindow
        return mainWindow.settings

    @property
    def config(self) -> iENUTSConfiguration:
        mainWindow: iShell = self.mainwindow
        return mainWindow.config

    @property
    def mainwindow(self) -> iShell:
        return super().mainwindow