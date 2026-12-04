# ====================================================================================================
from uuid import UUID, uuid4

# ====================================================================================================
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QBoxLayout,
    QLayout,
    QSizePolicy,
    QSpacerItem,
    QWidget,
)

from jAGFx.workflow import workflow, workflowMethod

# ====================================================================================================
from ...types.interface.components import iComponentBase
from ...types.interface.widgets.commandBar import (
    iCommandBar,
    iCommandBarButton,
    iCommandBarGroup,
)
from ...utilities import newLayout
from ..commandBar import CommandBar
from ..components import ComponentBase
from ..header import Header, HeaderIconPosition


# ====================================================================================================
@workflow("InitializeUI", "InitializeServices", "BindComponents")
class Page(QWidget, ComponentBase):
    OBJECT_NAME = "W_PAGE"
    def __init__(
        self, title: str, description: str = "", icon: QIcon | QPixmap | str | None = None,
        commandBarOn: bool = False, id: str | None = None,*args, **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self._id: str | UUID = uuid4() if id is None else id
        self._title = title
        self._description = description
        self._icon = icon
        self._isCommandBarOn: bool = commandBarOn

    @workflowMethod
    def BindComponents(self) -> None: ...
    @workflowMethod
    def InitializeServices(self) -> None: ...

    @workflowMethod
    def InitializeUI(self) -> None:
        titleText: str = self._title
        descriptionText: str = self._description
        iconData = self._icon
        isCommandBarOn: bool = self._isCommandBarOn
        OBJNAME: str = self.OBJECT_NAME

        del self._title
        del self._description
        del self._icon
        del self._isCommandBarOn

        self.setObjectName(OBJNAME)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        pageHeader: Header = Header(
            title=titleText,
            description=descriptionText,
            icon=iconData,
        )
        pageHeader.setObjectName(f"{OBJNAME}_HEADER")

        content: QWidget = QWidget()
        content.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        content.setObjectName(f"{OBJNAME}_CONTENT")

        cntLayout: QBoxLayout = newLayout(QBoxLayout, spacing=0, margins=(0, 0, 0, 0))
        cntLayout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        content.setLayout(cntLayout)

        commandBar: iCommandBar | None = CommandBar() if isCommandBarOn else None

        mainLayout: QBoxLayout = newLayout(
            QBoxLayout, spacing=0, margins=(0, 0, 0, 0),
            direction=QBoxLayout.Direction.TopToBottom,
        )
        mainLayout.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        mainLayout.addWidget(pageHeader)
        mainLayout.addWidget(content, 1)  # stretch — fills remaining height
        if commandBar is not None:
            mainLayout.addWidget(commandBar)

        self._header: Header = pageHeader
        self._content: QWidget = content
        self._commandBar: iCommandBar | None = commandBar

        self.setLayout(mainLayout)
        # Page.Layout (ComponentBase) targets the *content* slot, not mainLayout
        self._layout: QBoxLayout = cntLayout

    def addComponent(self, component: iComponentBase, stretch: int = 1) -> None:
        self.addWidget(component, stretch=stretch)

    def addWidget(self, widget: QWidget, stretch: int = 1) -> None:
        """Add to W_PAGE_CONTENT. stretch must be passed — default 1 fills area."""
        widget.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        widget.setMinimumSize(0, 0)
        self.Layout.addWidget(widget, stretch)

    def addSpacer(
        self, w: int = 0, h: int = 0,
        hData: QSizePolicy.Policy = QSizePolicy.Policy.Expanding,
        vData: QSizePolicy.Policy = QSizePolicy.Policy.Expanding,
    ) -> QSpacerItem:
        spacer: QSpacerItem = QSpacerItem(w, h, hData, vData)
        self.Layout.addSpacerItem(spacer)
        return spacer

    def _assertCommandBar(self) -> bool:
        if self._commandBar is None:
            warning("CommandBar not initialized")
            return False
        return True

    def addCommand(
        self, button: str | iCommandBarButton,
        group: str | iCommandBarGroup | None = None,
    ) -> None:
        if not self._assertCommandBar(): return
        self._commandBar.addButton(button, group)

    def addCommandStretch(self, stretch: int = 1) -> None:
        if not self._assertCommandBar(): return
        self._commandBar.addStretch(stretch)

    def addCommandGroup(self, name: str | iCommandBarGroup) -> None:
        if not self._assertCommandBar():
            return
        self._commandBar.addGroup(name)

    # ==================================================================================
    def _assertWarnHeader(self) -> bool:
        if not hasattr(self, "_header") or self._header is None:
            warning("Header not initialized")
            return False
        return True

    # ==================================================================================
    @property
    def Id(self) -> str | UUID:
        return self._id

    @Id.setter
    def Id(self, value: str | UUID) -> None:
        self._id = value

    @property
    def Title(self) -> str:
        if not self._assertWarnHeader(): return ""
        return self._header.Title

    @Title.setter
    def Title(self, value: str) -> None:
        if not self._assertWarnHeader(): return
        self._header.Title = value

    @property
    def Description(self) -> str:
        if not self._assertWarnHeader(): return ""
        return self._header.Description

    @Description.setter
    def Description(self, value: str) -> None:
        if not self._assertWarnHeader(): return ""
        self._header.Description = value

    @property
    def Icon(self) -> QIcon | QPixmap | None:
        if not self._assertWarnHeader(): return None
        return self._header.Icon

    @Icon.setter
    def Icon(self, value: QIcon | QPixmap | str | None) -> None:
        if not self._assertWarnHeader(): return
        self._header.Icon = value

    @property
    def IconPosition(self) -> HeaderIconPosition:
        if not self._assertWarnHeader():
            return HeaderIconPosition.TitleRow
        return self._header.IconPosition

    @IconPosition.setter
    def IconPosition(self, value: HeaderIconPosition) -> None:
        if not self._assertWarnHeader(): return
        self._header.IconPosition = value

    @property
    def CommandBarState(self) -> bool:
        return bool(self._commandBar)

    @CommandBarState.setter
    def CommandBarState(self, value: bool) -> None:
        self._setCommandBarState(value)

    def _setCommandBarState(self, value: bool) -> None:
        if bool(self._commandBar) == value: return
        if value:
            self._commandBar = CommandBar(parent=self)
        else:
            self._commandBar.deleteLater()
            self._commandBar = None

# ====================================================================================================
__all__ = ["Page"]