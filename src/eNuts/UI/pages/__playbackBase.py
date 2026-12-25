# ==================================================================================
from __future__ import annotations

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap

# ==================================================================================
from jAGFx.workflow import workflowMethod
from jAGQt.widgets import CanvasBase, GLCanvas
from jAGQt.widgets.page import Page

# ==================================================================================
from ...types.interface.application import iShell


# ==================================================================================
class PlaybackBase(Page):
    def __init__(
        self, title: str, description: str,
        icon: QIcon | QPixmap | str | None = None,
        commandBarOn: bool = False, id: str | None = None, *args, **kwargs
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

    def className(self) -> str:
        return type(self).__name__

    @workflowMethod
    def InitializeUI(self, view: type[CanvasBase] = GLCanvas) -> None:
        super().InitializeUI()

        
    @property
    def settings(self):
        mainWindow: iShell = self.mainwindow
        return mainWindow.settings

    @property
    def mainwindow(self) -> iShell:
        return super().mainwindow