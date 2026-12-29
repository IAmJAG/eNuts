# ==================================================================================
from asyncio import Event as asyncEvent
from typing import Optional

# ==================================================================================
from jAGFx.types.interface.configuration import iApplicationConfiguration
from jAGFx.workflow import workflow

# ==================================================================================
from ...application import Shell
from ...configuration import eNutsConfiguration
from ...types.interface.UI.windows import iENUTSWindow


# ==================================================================================
@workflow(
    "initializeSettings",
    "initializeUI",  
    "initializeServices",  
    "restoreWindowsState",
)
class ENUTSWindow(iENUTSWindow, Shell):
    OBJECT_NAME = "W_ENUTS_WINDOW"
    def __init__(
        self, shutdownEvent: asyncEvent,
        cfg: Optional[iApplicationConfiguration] = None, *args, **kwargs
    ) -> None:
        cfg = eNutsConfiguration() if cfg is None else cfg
        cfg.save()
        super().__init__(shutdownEvent, cfg, *args, **kwargs)

    
