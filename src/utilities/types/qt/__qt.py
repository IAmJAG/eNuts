# ==================================================================================
from typing import Union

# ==================================================================================
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QBoxLayout, QFrame, QGroupBox, QSizePolicy, QWidget

# ==================================================================================
# types
ROWTYPE: type[type] = Union[QFrame | QWidget | QGroupBox]
LAYOUTDIRECTION: type[QBoxLayout.Direction] = QBoxLayout.Direction
POLICY: type[QSizePolicy.Policy] = QSizePolicy.Policy
ALIGNMENT: type[Qt.AlignmentFlag] = Qt.AlignmentFlag

ICONTYPE: type[Union[QIcon, str, QPixmap]] = QIcon | str | QPixmap
# ==================================================================================
