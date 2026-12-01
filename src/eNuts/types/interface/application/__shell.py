# ==================================================================================
from __future__ import annotations

# ==================================================================================
from jAGQt.types.interface.window import iMainWindowBase

# ==================================================================================
from .__applicationInformation import iApplicationInformation
from .__ENUTSServices import iENUTSServices


# ==================================================================================
class iShell(iApplicationInformation):
    def _wInitializeUI(self: iMainWindowBase) -> None: ...

    @property
    def services(self) -> iENUTSServices: ...