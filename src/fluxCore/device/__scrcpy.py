# ==================================================================================
from typing import overload

# ==================================================================================
from adbutils import AdbDevice

# ==================================================================================
from utilities.asyncADB import ADBDevice, ADBShell

# ==================================================================================
from ..types.interface.device import iSCRCPY
from .__device import Device


# ==================================================================================
class SCRCPY(Device, iSCRCPY):
    def __init__(self, serial: str = "", name: str | None = None) -> None:
        Device.__init__(self, serial if serial else None, name)

        self._codecId: str = "h264"
        self._width: int = 0
        self._height: int = 0
        self._manufacturer: str | None = None
        self._model: str | None = None
        
        self.Properties.extend([
            "codecId", "manufacturer", "model"
        ])

    @property
    def serial(self) -> str | None:
        return self.id

    @property
    def codecId(self) -> str:
        return self._codecId

    @property
    def width(self) -> int:
        return self._width

    @property
    def height(self) -> int:
        return self._height
    
    @property
    def manufacturer(self) -> str: 
        return self._manufacturer

    @property
    def model(self) -> str: 
        return self._model

    def _update(
        self, device: str | iSCRCPY | None = None, width: int | None = None, height: int | None = None,
        codecId: str | None = None, manufacturer: str | None = None,
        model: str | None = None
    ):
        if isinstance(device, iSCRCPY):
            self.update(
                device.name, device.width, device.height, device.codecId,
                device.manufacturer, device.model
            )
            return

        super().update(device, width, height)
        self._codecId = codecId
        self._width = width
        self._height = height
        self._manufacturer = manufacturer
        self._model = model

    @overload
    def update(self, device: iSCRCPY): ...

    @overload
    def update(
        self, name: str | None = None, width: int | None = None, height: int | None = None,
        codecId: str | None = None, manufacturer: str | None = None,
        model: str | None = None
    ): ...

    def update(self, *args, **kwargs):
        self._update(*args, **kwargs)        

    async def _updateInfo(self, props: list = []):
        serial: str = self.id
        device: AdbDevice = await ADBDevice(serial)
        
        width, height = device.window_size()
        if "width" in props:
            self._width = width 

        if "height" in props:
            self._height = height 

        if "model" in props or "name" in props:
            self._model = model = await ADBShell(device, "getprop ro.product.model")
            self._name = model

        if "manufacturer" in props:
            self._manufacturer = await ADBShell(device, "getprop ro.product.manufacturer")

    def updateInfo(self, props: list = []):
        createTask(self._updateInfo, props)
        