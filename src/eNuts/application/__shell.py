# ==================================================================================
from __future__ import annotations

# ==================================================================================
from PySide6.QtCore import QByteArray, QRect, QSettings, Qt
from PySide6.QtWidgets import QMainWindow

# ==================================================================================
from jAGFx.types.interface.communication import iRelayManager
from jAGFx.workflow import workflow, workflowMethod
from jAGQt.types.interface.window import iMainWindowBase

# ==================================================================================
from ..types.interface.application import iENUTSServices, iShell
from .__applicationInformation import ApplicationInformation
from .__ENUTSServices import eNutsServices
from .workspace import WorkSpace


# ==================================================================================
@workflow("initializeSettings", "initializeUI", "initializeServices")
class Shell(iShell, ApplicationInformation):    
    @workflowMethod
    def initializeUI(self: iMainWindowBase | QMainWindow) -> None:
        super().initializeUI()
        verbose("ENTER")
        try:
            central: WorkSpace = WorkSpace(title=self.title, parent=self)
            self.setCentralWidget(central)

        finally:
            verbose("EXIT")

    @workflowMethod
    def initializeServices(self):
        verbose("ENTER")
        self._services: iENUTSServices = eNutsServices("eNutsRelays")
        verbose("EXIT")

    @workflowMethod
    def initializeSettings(self) -> None:
        verbose("ENTER")
        company = self.company or "jAGQt"
        appId = self.applicationId or "modernWindow"
        self._qsettings = QSettings(company, appId)
        verbose("EXIT")

    @workflowMethod
    def restoreWindowsState(self) -> None:
        verbose("ENTER")
        self.restoreWindowsState()
        verbose("EXIT")

    def saveWindowState(self) -> None:
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", int(self.windowState().value))

    async def waitForShutdown(self) -> None:
        relayManager: iRelayManager | None = getattr(self, "_relayManager", None)
        if relayManager is not None:
            await relayManager.waitForShutdown()

    def restoreWindowsState(self) -> None:
        if self.settings.contains("geometry"):
            geo = self.settings.value("geometry")
            if isinstance(geo, QByteArray) and not geo.isEmpty():
                self.restoreGeometry(geo)

            elif isinstance(geo, (bytes, bytearray)) and len(geo) > 0:
                self.restoreGeometry(QByteArray(geo))

            elif isinstance(geo, QRect) and geo.isValid():
                self.setGeometry(geo)

        if self.settings.contains("windowState"):
            try:
                state = int(self.settings.value("windowState"))
                self.setWindowState(Qt.WindowState(state))

            except (TypeError, ValueError) as ex:
                warning(
                    f"[Shell] restoreWindowsState invalid windowState={self.settings.value('windowState')!r}: {ex}"
                )

    @property
    def services(self) -> iENUTSServices:
        return self._services

    @property
    def settings(self) -> QSettings:
        return self._qsettings

    @settings.setter
    def settings(self, value: QSettings) -> None:
        self._qsettings = value

    def closeEvent(self, event) -> None:
        self.saveWindowState()
        self._shutdownEvent.set()
        super().closeEvent(event)
