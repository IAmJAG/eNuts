# ==================================================================================
from __future__ import annotations

# ==================================================================================
from multiprocessing import Process, Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.relay import Proxy, setProxyHandler

# ==================================================================================
from ....types.interface.services import iDeviceManager
from ...serviceMessasges.deviceDiscovery import (
    DeviceAdded,
    DeviceDiscoveryStarted,
    DeviceDiscoveryStopped,
    DeviceListInitialized,
    DeviceRemoved,
)


# ==================================================================================
class DeviceManager(iDeviceManager, Proxy):
    def __init__(
        self, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ):    
        Proxy.__init__(self, clientId, process, shutdownEvent, inQueue, outQueue)
        self._devices: dict[str, iDevice] = dict[str, iDevice]()
        setProxyHandler(clientId, DeviceListInitialized, self._deviceListInitialized)
        setProxyHandler(clientId, DeviceAdded, self._deviceAdded)
        setProxyHandler(clientId, DeviceRemoved, self._deviceRemoved)
        setProxyHandler(clientId, DeviceDiscoveryStarted, self._deviceDiscoveryStarted)
        setProxyHandler(clientId, DeviceDiscoveryStopped, self._deviceDiscoveryStopped)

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

    async def _deviceDiscoveryStopped(self, message: DeviceDiscoveryStopped):
        self.raiseEvent("DEVICE_DISCOVERY_ENDED")
        return True
    
    async def _deviceListInitialized(self, message: DeviceListInitialized) -> bool:        
        newDevices: list[iDevice] = list(message.devices.values())
        for device in newDevices: self.addDevice(device)
        debug(f"Initial device list acquired... {message}", color="purple")
        self.raiseEvent("DEVICE_LIST_INITIALIZED", newDevices)
        return True

    async def _deviceAdded(self, message: DeviceAdded) -> bool:
        newDevice: iDevice = message.device
        debug(f"Device added id={newDevice.id}", color="purple")
        self.addDevice(newDevice)
        self.raiseEvent("DEVICE_ADDED", newDevice)
        return True

    async def _deviceRemoved(self, message: DeviceRemoved) -> bool:
        newDevice: iDevice = message.device
        debug(f"Device removed id={newDevice.id}", color="purple")
        self.removeDevice(newDevice)
        self.raiseEvent("DEVICE_REMOVED", newDevice)
        return True
# endregion
