# ==================================================================================
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QBoxLayout, QMainWindow, QWidget

# ==================================================================================
from jAGFx.workflow import workflow, workflowMethod

# ==================================================================================
from ...types.interface.window import iWindowBase
from ...widgets.components import ComponentBase, ObjectName


# ==================================================================================
@workflow
class WindowBase(iWindowBase, ComponentBase, ObjectName, QMainWindow):
    OBJECT_NAME = "W_WINDOW_BASE"
    def __init__(self, frameless: bool = False, *args, **kwargs):
        verbose("ENTRY")
        layout: QBoxLayout = kwargs.pop("layout", None)
        super().__init__(*args, **kwargs)        
        if frameless: self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self._layout: QBoxLayout = layout
        verbose("EXIT")

    @workflowMethod
    def initializeUI(self) -> None:
        verbose("ENTER w") 
        layout: QBoxLayout = self._layout if hasattr(self, "_layout") else None
        if layout is None:
            layout: QBoxLayout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
            layout.setSpacing(0)
            layout.setContentsMargins(0, 0, 0, 0)

        central: QWidget = self.centralWidget()
        if central is None: central: QWidget = QWidget(self)        
        central.setLayout(layout)
        self._layout: QBoxLayout = layout        
        verbose("EXIT w") 
        



        

        
