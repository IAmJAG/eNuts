# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.relay import Proxy
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy

# ==================================================================================
from ....types.interface.services import iDeviceManager
from .messages import DeviceAdded, DeviceListInitialized, DeviceRemoved


# ==================================================================================
class DeviceManager(iDeviceManager, Proxy):
    def __init__(self, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):    
        Proxy.__init__(self, clientId=clientId, process=process, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._devices: dict[str, iDevice] = dict[str, iDevice]()

    @property
    def devices(self) -> dict[str, iDevice]:
        return self._devices.copy()

    def addDevice(self, device: iDevice):
        self._devices[device.id] = device

    def removeDevice(self, device: str | iDevice) -> iDevice:
        device: str = device if isinstance(device, str) else device.id
        return self._devices.pop(device, None)

    # async def processMessage(self, msg: iMessage, handled: bool = False):        
    #     if handled: return
        
    #     if isinstance(msg, DeviceListInitialized) and not handled:
    #         newDevices: list[iDevice] = list(msg.payload.values())            
    #         for device in newDevices: self.addDevice(device)
    #         verbose(f"Initial device list acquired... {self._devices.keys()}")      
    #         self.raiseEvent("DEVICE_LIST_INITIALIZED", newDevices)
    #         handled = True

    #     if isinstance(msg, DeviceAdded) and not handled:
    #         newDevice: iDevice = msg.device
    #         verbose(f"Device added id={newDevice.id}")
    #         self.addDevice(newDevice)
    #         self.raiseEvent("DEVICE_ADDED", newDevice)
    #         handled = True

    #     if isinstance(msg, DeviceRemoved) and not handled:
    #         newDevice: iDevice = msg.device
    #         verbose(f"Device removed id={newDevice.id}")
    #         self.removeDevice(newDevice)
    #         self.raiseEvent("DEVICE_REMOVED", newDevice)
    #         handled = True

    #     await Proxy.processMessage(self, message=msg, handled=handled)
