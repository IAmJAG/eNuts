# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import sleep as asyncSleep
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent

# ====================================================================================================
from adbutils import AdbDevice

# ====================================================================================================
from fluxCore.device import SCRCPYDevice
from fluxCore.types.interface.device import iDevice
from jAGFx.IPC.message import Handshake
from jAGFx.IPC.relay import Client
from jAGFx.types.interface.communication import iMessage
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy
from utilities.asyncADB import ADBDevices

# ====================================================================================================
from .messages import (
    DeviceAdded,
    DeviceDiscoveryEnded,
    DeviceDiscoveryStarted,
    DeviceListInitialized,
    DeviceRemoved,
)

# ====================================================================================================
_POLL_INTERVAL: float = 0.1
_TASK_DISCOVERY: str = "DISCOVERY"
# ====================================================================================================

# ====================================================================================================
class DeviceDiscovery(Client):
    def __init__(self, clientId: str, shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue):
        trace("ENTER", color="blue")
        Client.__init__(
            self, clientId=clientId, shutdownEvent=shutdownEvent,
            inQueue=inQueue, outQueue=outQueue
        )
        trace("EXIT", color="blue")

    @classmethod
    def createProxy(
        cls, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue,
    ) -> iProxy:
        warning(
            "Not implemented yet.",
            err=NotImplementedError("Must implement deviceDescovery Proxy"),
        )
        super().createProxy(clientId, process, shutdownEvent, inQueue, outQueue)

    async def receive(self, message: iMessage) -> bool:
        if isinstance(message, Handshake):
            self._tasks[_TASK_DISCOVERY] = createTask(self._discovery)            
        return await super().receive(self, message=message)
        
    async def _discovery(self) -> None:
        def isShuttingDown() -> bool: ...
        isShuttingDown = self._shutdownEvent.is_set

        async def _getDevices() -> dict[str, iDevice]:
            found: dict[str, AdbDevice] = await ADBDevices()
            devices: dict[str, iDevice] = {}
            for serial in found: devices[serial] = SCRCPYDevice(ident=serial)
            return devices

        try:
            msgStarted: DeviceDiscoveryStarted = DeviceDiscoveryStarted()
            verbose("Device discovery started; requesting initial ADB device list")
            await self.dispatch(msgStarted)

            connectedDevices: dict[str, iDevice] = await _getDevices()
            trace(
                "initial discovery: \n"
                f"\tcount={len(connectedDevices)} "
                f"\tids={list(connectedDevices.keys())}", color="blue"
            )

            msgDLI: DeviceListInitialized = DeviceListInitialized(devices=connectedDevices)
            await self.dispatch(msgDLI)

            devices: dict[str, iDevice] = connectedDevices

            while not isShuttingDown():
                connectedDevices: dict[str, iDevice] = await _getDevices()
                curIds = set(connectedDevices.keys())
                oldIds = set(devices.keys())
                addedIds = curIds - oldIds
                removedIds = oldIds - curIds

                verbose(
                    "Device poll: \n"
                    f"\tcurrent={sorted(curIds)} previous={sorted(oldIds)} "
                    f"\tadded={sorted(addedIds)} removed={sorted(removedIds)}"
                )

                for deviceId in addedIds:
                    device: iDevice = connectedDevices.get(deviceId, None)
                    if device is not None:
                        devices[deviceId] = device
                        deviceAdded: DeviceAdded = DeviceAdded(device=device)
                        verbose(f"New device found id={deviceId}")
                        await self.dispatch(deviceAdded)

                for deviceId in removedIds:
                    device: iDevice = devices.pop(deviceId, None)
                    if device is not None:
                        deviceRemoved: DeviceRemoved = DeviceRemoved(device=device)
                        verbose(f"Device removed id={deviceId}")
                        await self.dispatch(deviceRemoved)

                if not isShuttingDown():
                    await asyncSleep(_POLL_INTERVAL)

        finally:
            msgEnded: DeviceDiscoveryEnded = DeviceDiscoveryEnded()
            verbose("Device discovery ended; dispatching DeviceDiscoveryEnded")
            await self.dispatch(msgEnded)
    
# ====================================================================================================
__all__ = ["DeviceDiscovery"]
