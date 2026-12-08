# ==================================================================================
from uuid import UUID, uuid4

# ==================================================================================
from jAGFx.serializer import Serializable

# ==================================================================================
from ..types.interface.device import iDevice


# ==================================================================================
class Device(Serializable, iDevice):
    def __init__(
        self, ident: str | UUID | None = None, 
        name: str | None = None,
        width: int | None = None, height: int | None = None
    ) -> None:
        super().__init__()
        self._id: str | UUID = ident or uuid4()
        self._name: str | None = name 
        self._width: int = width    
        self._height: int = height

        self.Properties.extend(["id", "name", "width", "height"])

    def updateInfo(self, props: list = []): 
        warning("updateInfo not implemented.")

    def update(self, name: str | None = None, width: int | None = None, height: int | None = None):
        self._name = name or self._name
        self._width = width or self._width
        self._height = height or self.height

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str | None:
        if self._name is None: self.updateInfo(["name"])
        return self._name

    @property
    def width(self) -> int: 
        if self._width is None: self.updateInfo("width")
        return self._width
    
    @property
    def height(self) -> int: 
        if self._height is None: self.updateInfo("height")
        return self._height