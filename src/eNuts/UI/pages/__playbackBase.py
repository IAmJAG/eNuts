# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional, Type, Union

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QSizePolicy, QWidget

# ==================================================================================
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.widgets import CanvasBase, GLCanvas
from jAGQt.widgets.page import Page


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

    def deactivate(self):
        trace(f"{self.Name} deactivation not implemented yet" )

    def activate(self):
        trace(f"{self.Name} activation not implemented yet")

    @workflowMethod
    def InitializeUI(self, view: type[CanvasBase] = GLCanvas) -> None:
        super().InitializeUI()

        streamView: QWidget = view(bg="##1a1a1a")
        streamView.setObjectName(f"{self.OBJECT_NAME}_STREAM")
        streamView.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.addWidget(streamView, stretch=1)
        streamView.setMinimumSize(320, 240)

        self._streamView = streamView
        verbose(
            f"[{self.className()}] PlaybackBase id={self.Id!r} "
            f"class={self.className()} stream={streamView.objectName()!r}"
        )
