# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Proxy

# ==================================================================================
from ....types.interface.services import iDeviceManager
from .messages import (
    DeviceAdded,
    DeviceDiscoveryEnded,
    DeviceDiscoveryStarted,
    DeviceListInitialized,
    DeviceRemoved,
)


# ==================================================================================
class DeviceManager(iDeviceManager, Proxy):
    def __init__(self, clientId: str, process: Process, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):    
        Proxy.__init__(self, clientId=clientId, process=process, shutdownEvent=shutdownEvent, inQueue=inQueue, outQueue=outQueue)
        self._devices: dict[str, iDevice] = dict[str, iDevice]()
        MESSAGE_HANDLER_MAP[DeviceListInitialized] = self._deviceListInitialized
        MESSAGE_HANDLER_MAP[DeviceAdded] = self._deviceAdded
        MESSAGE_HANDLER_MAP[DeviceRemoved] = self._deviceRemoved
        MESSAGE_HANDLER_MAP[DeviceDiscoveryStarted] = self._deviceDiscoveryStarted
        MESSAGE_HANDLER_MAP[DeviceDiscoveryEnded] = self._deviceDiscoveryEnded

    @property
    def devices(self) -> dict[str, iDevice]:
        return self._devices.copy()

    def addDevice(self, device: iDevice):
        self._devices[device.id] = device

    def removeDevice(self, device: str | iDevice) -> iDevice:
        device: str = device if isinstance(device, str) else device.id
        return self._devices.pop(device, None)

# region [MESSAGE HANDLERS]
    async def _deviceDiscoveryStarted(self, message: DeviceDiscoveryStarted):
        self.raiseEvent("DEVICE_DISCOVERY_STARTED")
        return True

    async def _deviceDiscoveryEnded(self, message: DeviceDiscoveryEnded):
        self.raiseEvent("DEVICE_DISCOVERY_ENDED")
        return True
    
    async def _deviceListInitialized(self, message: DeviceListInitialized) -> bool:
        newDevices: list[iDevice] = list(message.devices.values())            
        for device in newDevices: self.addDevice(device)
        trace(f"Initial device list acquired... {[f"{key}\n" for key in self._devices.keys()]}", color="purple")
        self.raiseEvent("DEVICE_LIST_INITIALIZED", newDevices)
        return True

    async def _deviceAdded(self, message: DeviceAdded) -> bool:
        newDevice: iDevice = message.device
        trace(f"Device added id={newDevice.id}", color="purple")
        self.addDevice(newDevice)
        self.raiseEvent("DEVICE_ADDED", newDevice)
        return True

    async def _deviceRemoved(self, message: DeviceRemoved) -> bool:
        newDevice: iDevice = message.device
        trace(f"Device removed id={newDevice.id}", color="purple")
        self.removeDevice(newDevice)
        self.raiseEvent("DEVICE_REMOVED", newDevice)
        return True
# endregion