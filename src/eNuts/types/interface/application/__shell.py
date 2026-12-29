# ==================================================================================
from __future__ import annotations

# ==================================================================================
from PySide6.QtCore import QSettings

# ==================================================================================
from .__applicationInformation import iApplicationInformation
from .__ENUTSServices import iENUTSServices


# ==================================================================================
class iShell(iApplicationInformation):
    @property
    def services(self) -> iENUTSServices: ...
    @property
    def settings(self) -> QSettings: ...