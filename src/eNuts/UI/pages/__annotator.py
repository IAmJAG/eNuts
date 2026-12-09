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
class Annotator(PlaybackBase):
    """
    Video / image annotator page (view only).

    Inherits playback layout (Page chrome + GLImage). Annotation tools and
    stream attach are deferred.
    """
    def __init__(
        self, title: str, description: str = "",
        icon: Optional[Union[QIcon, QPixmap, str]] = None, commandBarOn: bool = False,
        id: Optional[str] = None, *args, **kwargs,
    ) -> None:
        super().__init__(title=title, description=description, icon=icon,
            commandBarOn=commandBarOn, id=id, *args, **kwargs,
        )

    @workflowMethod
    def InitializeUI(self) -> None:
        super().InitializeUI()
        verbose(f"[pages] Annotator page id={self.Id!r}")
