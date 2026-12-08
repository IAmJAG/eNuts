# ==================================================================================
from __future__ import annotations

# ==================================================================================
from PySide6.QtCore import QSettings

from jAGFx.workflow import workflowMethod

# ==================================================================================
from jAGQt.types.interface.window import iMainWindowBase

# ==================================================================================
from .__applicationInformation import iApplicationInformation
from .__ENUTSServices import iENUTSServices


# ==================================================================================
class iShell(iApplicationInformation):
    @workflowMethod
    def InitializeUI(self: iMainWindowBase) -> None: ...

    @property
    def services(self) -> iENUTSServices: ...
    @property
    def settings(self) -> QSettings: ...