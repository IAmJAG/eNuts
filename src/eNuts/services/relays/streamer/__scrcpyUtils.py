# ==================================================================================
from asyncio import sleep as asyncSleep
from socket import socket

# ==================================================================================
from adbutils import AdbConnection, AdbDevice, AdbError, Network

# ==================================================================================
from fluxCore.globals.scrcpy import (
    G_SCRCPY_ANDROID_PATH,
    G_SCRCPY_JAR_NAME,
    G_SCRCPY_SERVER_PATH,
)

# ==================================================================================
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from utilities.asyncADB import dirInfo, pushFile

try:
    from av.codec.hwaccel import HWAccel, hwdevices_available

    C_HAS_HWACCEL = True

except ImportError:
    debug(
        "WARNING: decodeToGpu=True requires a PyAV build with av.codec.hwaccel.HWAccel. "
    )
    HWAccel = None
    hwdevices_available = None
    C_HAS_HWACCEL = False

# ==================================================================================
from .__exceptions import (
    SCRCPYPushException,
    SCRCPYStreamException,
)


# ====================================================================================================
async def deployServer(
    device: AdbDevice, cfg: iSCRCPYConfig, timeout: int = 3000,
) -> AdbConnection:
    androidPath: str = cfg.androidPath
    serverPath: str = cfg.serverPath
    jarName: str = cfg.jarName

    if not await pushSCRCPYServer(device, androidPath, serverPath, jarName, timeout):
        raise SCRCPYPushException(device.serial)

    cmds: list[str] = cfg.buildCommands()
    cmd: str = " ".join(cmds)
    debug(f"cmd={cmd!r} field_scid={cfg.scid!r}")
    strmServer: AdbConnection = device.shell(cmd, stream=True)

    if strmServer is None: raise Exception("Unable to start Stream Server(SCRCPY)")
    return strmServer

# ====================================================================================================
async def pushSCRCPYServer(
    device: AdbDevice, androidPath: str = G_SCRCPY_ANDROID_PATH, serverPath: str = G_SCRCPY_SERVER_PATH,
    JARName: str = G_SCRCPY_JAR_NAME, timeout: int = 3000,
):
    # retry every 100ms
    for _ in range(timeout // 100):
        try:
            if await isSCRCPYServerDeployed(device, androidPath, JARName): return True

            await pushFile(device, serverPath, androidPath)
            return True

        except AdbError as ex:
            await asyncSleep(0.01)

        except Exception as ex:  # noqa: BLE001
            debug(f"Error pushing scrcpy server {ex}")
            raise SCRCPYStreamException(device.serial)

    raise ConnectionError(f"Failed to push scrcpy server file after {timeout / 1000} seconds")

# ====================================================================================================
async def isSCRCPYServerDeployed(device: AdbDevice, path: str = G_SCRCPY_ANDROID_PATH, JARName: str = G_SCRCPY_JAR_NAME):
    try:
        pathInfo = await dirInfo(device, path)
        for info in pathInfo:
            if info.path == JARName:
                return True

        return False

    except AdbError:
        return False

# ====================================================================================================
async def getSCRCPYADBSocket(device: AdbDevice, scid: str, timeout: int = 3000) -> socket:
    sSocket: socket = None
    if scid is None:
        name = "scrcpy"

    else:
        scid = int(scid)
        name = f"scrcpy_{scid:08x}"

    verbose(f"scid={scid!r} name={name!r} timeout={timeout}")

    # retry every 100ms
    for i in range(timeout // 100):
        try:
            sSocket: socket = device.create_connection(Network.LOCAL_ABSTRACT, name)
            verbose(f"connected name={name!r} attempt={i}")
            break

        except AdbError as ex:
            if i == 0 or i == (timeout // 100) - 1: verbose(f"missed name={name!r} attempt={i} err={ex!r}")
            await asyncSleep(0.01)

    else:
        raise ConnectionError("Failed to connect scrcpy-server after 3 seconds")

    return sSocket