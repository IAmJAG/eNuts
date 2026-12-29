# ====================================================================================================
from typing import Optional

# ====================================================================================================
from PySide6.QtCore import QMargins
from PySide6.QtWidgets import QBoxLayout, QFrame, QGroupBox, QWidget

# ====================================================================================================
from ..types.qt import LAYOUTDIRECTION, POLICY, ROWTYPE
from .__defsAndConsts import DEF_LAYOUT_SPACING, DEF_ROW_MARGINS, ROW_HEIGHT


# ====================================================================================================
def newRow(
    rowType: Optional[ROWTYPE] = QFrame, title: Optional[str] = "",
    margins: Optional[QMargins] = DEF_ROW_MARGINS, spacing: Optional[int] = DEF_LAYOUT_SPACING,
    hPolicy: Optional[POLICY] = POLICY.Expanding, vPolicy: Optional[POLICY] = POLICY.Fixed,
    direction: Optional[LAYOUTDIRECTION] = LAYOUTDIRECTION.LeftToRight
) -> QBoxLayout:
    layout: QBoxLayout = QBoxLayout(direction)
    layout.setContentsMargins(margins)
    layout.setSpacing(spacing)

    row: QWidget = rowType(title=title) if issubclass(rowType, QGroupBox) else rowType()

    row.setSizePolicy(hPolicy, vPolicy)    
    row.setFixedHeight(ROW_HEIGHT)
    row.setLayout(layout)
    return row