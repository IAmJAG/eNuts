# ==================================================================================
from __future__ import annotations

# ==================================================================================
from typing import Optional, Union

# ==================================================================================
from PySide6.QtGui import QIcon, QPixmap

# ==================================================================================
from jAGFx.workflow import workflowMethod

# ==================================================================================
from .__playbackBase import PlaybackBase

# ==================================================================================
ICON_TYPE: type = Union[QIcon, QPixmap, str]
# ==================================================================================

# ==================================================================================
class Annotator(PlaybackBase):
    def __init__(
        self, title: str, description: str = "",
        icon: Optional[ICON_TYPE] = None, commandBarOn: bool = False,
        id: Optional[str] = None, *args, **kwargs,
    ) -> None:
        super().__init__(
            title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        verbose(f"[pages] Annotator page id={self.Id!r}")
