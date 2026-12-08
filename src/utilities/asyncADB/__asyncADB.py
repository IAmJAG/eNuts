# ==================================================================================================
from asyncio import to_thread
from typing import Dict, List

# ==================================================================================================
from adbutils import AdbDevice, adb
from adbutils.errors import AdbError

# ==================================================================================================
from fluxCore.device import Device
from fluxCore.emitters import SCRCPYEmitter
from fluxCore.types.interface.device import iDevice
from fluxCore.types.interface.emitters import iSCRCPYEmitter


# ==================================================================================================
async def ADBDevice(serial: str) -> AdbDevice | None:
    try:
        device: AdbDevice = await to_thread(adb.device, serial)
        return device

    except AdbError:
        return None
    
# ==================================================================================================
async def dirInfo(device: AdbDevice, path: str):
    return await to_thread(device.sync.list, path)

# ==================================================================================================
async def pushFile(device: AdbDevice, serverPath: str, androidPath: str):
    await to_thread(device.sync.push, serverPath, androidPath)

# ==================================================================================================
async def ADBDevices() -> dict[str, AdbDevice]:
    deviceList: list[AdbDevice] = await to_thread(adb.device_list)
    devices: list[AdbDevice] = list(deviceList)
    return {d.serial: d for d in (devices or [])}

# ==================================================================================================
async def ADBShell(device: AdbDevice, cmd: str) -> str:
    try:
        return await to_thread(device.shell, cmd)

    except RuntimeError as ex:
        if ex.args[0] == "no running event loop":
            warning(f"Device {device.serial} not found")
            return None
        
        raise ex

# ==================================================================================================
async def Devices()-> dict[str, iDevice]:
    adbDevices: dict[str, AdbDevice] = await ADBDevices()
    devices: dict[str, iDevice] = {}
    for serial, device in adbDevices.items():
        serial: str = device.serial
        try:
            model: str = await ADBShell(device, "getprop ro.product.model")
            manufacturer: str = await ADBShell(device, "getprop ro.product.manufacturer")

            width, height = device.window_size()

            name: str = f"{manufacturer}:{model}"
            _device: iDevice = Device(serial, name, width, height)
            devices[serial] = _device

        except AdbError:            
            # raise Exception("Device no longer available") from ae
            continue

        except Exception:
            raise

    return devices

# ==================================================================================================
async def SCRCPYDevices() -> dict[str, iSCRCPYEmitter]:
    adbDevices: dict[str, AdbDevice] = await ADBDevices()
    scrcpyDevices: dict[str, iDevice] = {}
    for d in adbDevices.values():
        serial: str = d.serial
        try:
            model: str = await ADBShell(d, "getprop ro.product.model")
            manufacturer: str = await ADBShell(d, "getprop ro.product.manufacturer")

        except AdbError:
            raise

        display = (model or "").strip() or (manufacturer or "").strip() or serial

        # Global emitter handle for this serial (not started yet).
        emitter: iSCRCPYEmitter = SCRCPYEmitter(serial, display)
        scrcpyDevices[serial] = emitter

    return scrcpyDevices
