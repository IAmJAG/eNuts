# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import (
    AbstractEventLoop,
    CancelledError,
    Task,
    get_running_loop,
    to_thread,
    wait_for,
)
from asyncio import (
    TimeoutError as AsyncTimeoutError,
)
from asyncio import (
    sleep as asyncSleep,
)
from socket import socket

# ==================================================================================
from typing import Optional

# ==================================================================================
from adbutils import AdbConnection, AdbDevice, adb
from av import InvalidDataError, VideoCodecContext

# ==================================================================================
from jAGFx.services import AsyncService
from utilities.asyncADB import ADBDevice

# ==================================================================================
from ..configurations.scrcpy import SCRCPYConfig
from ..devices import SCRCPY
from ..packets import TensorPacket
from ..sockets import ControlSocket, VideoSocket
from ..types.interface.device import iDevice
from ..types.interface.packets import iImagePacket
from ..types.interface.sockets import iControlSocket, iVideoSocket
from ..utilities.pyav import createCodecContext
from ..utilities.scrcpy import deployServer, getSCRCPYADBSocket

# ==================================================================================
C_METADATA_TIMEOUT_S: float = 15.0
# ==================================================================================


# ==================================================================================
class SCRCPYEmitter(AsyncService, SCRCPY):
    def __init__(self, serial: str, name: str | None = None, options: SCRCPYConfig | None = None) -> None:

        super(AsyncService, self).__init__(work=self.work, name=name)
        super(SCRCPY, self).__init__(serial=serial, name=name)

        self._options: SCRCPYConfig = options or SCRCPYConfig()
        self._vSocket: iVideoSocket | None = None
        self._cSocket: iControlSocket | None = None
        self._streamServer: AdbConnection | None = None
        self._codecContext: VideoCodecContext | None = None

    @classmethod
    def toSCRCPY(cls, emitter: SCRCPYEmitter) -> SCRCPY:
        return cls.toDevice(emitter)

    @classmethod
    def toDevice(self, device: iDevice) -> iDevice | None:
        scrcpy: SCRCPY = SCRCPY(serial=str(device.id), name=device.name)
        scrcpy.update(
            codecId=device.codecId,
            width=device.width,
            height=device.height,
        )
        return scrcpy

    @property
    def ControlSocket(self) -> iControlSocket | None:
        if not hasattr(self, "_cSocket"): return None
        return self._cSocket

    async def _raiseError(self, phase: str, message: str) -> None:
        self.raiseEvent("ON_ERROR", RuntimeError(f"[SCRCPY] {phase}: {message}"))

    async def work(self, *args, **kwargs):
        sckt: iVideoSocket = self._vSocket
        if sckt is None:
            return
        n = 0
        try:
            while self.isRunning:
                try:
                    frame: iImagePacket = await sckt.asyncReceiveSingleFrame()
                    n += 1
                    if n <= 3 or n % 30 == 0:
                        trace(
                            f"frame id={self.id!r} n={n} bytes={len(frame.payload)} "
                            f"config={frame.isConfig} key={frame.isKeyFrame}"
                        )
                    await self.raiseEvent("ON_FRAME", frame)

                except CancelledError:                    
                    raise

                except InvalidDataError:
                    await asyncWait(0)
                    continue

                except Exception as ex:
                    await self._raiseError("work", str(ex))
                    raise

                await asyncWait(0)

        finally:
            pass

    async def _recvExact(
        self, sckt: iVideoSocket, numBytes: int, phase: str, timeout: float
    ) -> bytes:
        try:
            return await wait_for(sckt.receive(numBytes), timeout=timeout)
        except AsyncTimeoutError as ex:
            raise ConnectionError(
                f"metadata {phase}: timed out after {timeout:.1f}s "
                f"waiting for {numBytes}B id={self.id!r} "
                f"(scrcpy server did not write the expected header; inspect device/encoder)"
            ) from ex

    async def _updateMetadata(
        self,
        sckt: iVideoSocket,
        timeout: float = C_METADATA_TIMEOUT_S,
        *,
        tunnelForward: bool = True,
    ) -> None:
        trace(
            f"metadata begin id={self.id!r} timeout={timeout:.1f}s "
            f"tunnelForward={tunnelForward}"
        )

        try:
            if tunnelForward:
                dummy = await self._recvExact(sckt, 1, "dummy", timeout)
                trace(f"metadata dummy id={self.id!r} byte={dummy[0]!r}")

            deviceName: bytes = await self._recvExact(sckt, 64, "deviceName", timeout)
            if deviceName and deviceName[0] == 0x00:
                deviceName = deviceName[1:] + await self._recvExact(
                    sckt, 1, "deviceName.pad", timeout
                )

            codecIdRaw: bytes = await self._recvExact(sckt, 4, "codecId", timeout)
            widthRaw: bytes = await self._recvExact(sckt, 4, "width", timeout)
            heightRaw: bytes = await self._recvExact(sckt, 4, "height", timeout)

        except ConnectionError:
            raise

        lCodecId: str = (
            codecIdRaw.decode("ascii", errors="replace").strip("\x00") or "h264"
        )

        lWidth: int = int.from_bytes(widthRaw, "big")
        lHeight: int = int.from_bytes(heightRaw, "big")
        lName: str = deviceName.split(b"\x00", 1)[0].decode("utf-8", errors="replace")
        self._name = lName

        self.update(codecId=lCodecId, width=lWidth, height=lHeight)
        headerBytes = (1 if tunnelForward else 0) + len(deviceName) + 12
        trace(
            f"metadata id={self.id!r} name={lName!r} codec={lCodecId!r} "
            f"{lWidth}x{lHeight} header={headerBytes}B"
        )

        me: SCRCPY = self.toSCRCPY(self)
        self.raiseEvent("ON_METADATA_UPDATE", me)

    async def initialize(self, GPUID: int = 0, GPUReady: bool = True) -> None:
        try:
            self.setSuppressEvent(True)

            device: AdbDevice = await ADBDevice(self.serial)
            cfg: SCRCPYConfig = self._options
            tunnelForward = bool(cfg.tunnelForward)
            wantControl = bool(cfg.control)

            trace(
                f"initialize id={self.id!r} field_scid={cfg._scid!r} "
                f"before deploy control={wantControl} cleanup={cfg.cleanup} "
                f"maxSize={cfg.maxSize} logLevel={cfg.logLevel}"
            )

            try:
                streamServer: AdbConnection = await to_thread(
                    deployServer, device, cfg, cfg.serverPath, 3000,
                )

            except Exception as ex:
                await self._raiseError(
                    "initialize.deploy",
                    f"Failed to deploy scrcpy server: {ex}",
                )
                raise

            if streamServer is None:
                await self._raiseError(
                    "initialize.deploy",
                    "Failed to deploy scrcpy server (deployServer returned None)",
                )
                raise RuntimeError("Failed to deploy scrcpy server")

            await asyncSleep(0.05)
            asyncLoop: AbstractEventLoop = get_running_loop()

            try:
                trace(
                    f"initialize id={self.id!r} socket scid={cfg.scid!r} "
                    f"field_scid={cfg._scid!r} tunnelForward={tunnelForward} "
                    f"control={wantControl}"
                )
                vSCKT: socket = await to_thread(
                    getSCRCPYADBSocket, device, cfg.scid, 3000
                )
                self._vSocket = VideoSocket(
                    vSCKT, loop=asyncLoop, packetType=TensorPacket
                )
                trace(f"initialize video socket id={self.id!r} ok")

                if wantControl:
                    cSCKT: socket = await to_thread(
                        getSCRCPYADBSocket, device, cfg.scid, 3000
                    )
                    self._cSocket = ControlSocket(cSCKT, loop=asyncLoop)
                    trace(f"initialize control socket id={self.id!r} ok")

                await self._updateMetadata(
                    self._vSocket, tunnelForward=tunnelForward
                )

            except Exception as ex:
                await self._raiseError(
                    "initialize.socket",
                    f"Socket or metadata failure: {ex}",
                )
                raise

            try:
                self._codecContext = createCodecContext(
                    self.codecId, GPUID=GPUID, GPUReady=GPUReady
                )
                self.setSuppressEvent(False)

                self._streamServer = streamServer
                self.raiseEvent("ON_INITIALIZED", self._codecContext)

            except Exception as ex:
                await self._raiseError(
                    "initialize.codec",
                    f"Codec context creation failed: {ex}",
                )
                raise

        finally:
            self.setSuppressEvent(False)

    def start(self, *args, **kwargs):
        task: Task = None
        if self._streamServer is None:
            task = createTask(self.initialize, *args, **kwargs)

        if task is None:
            return super().start(*args, **kwargs)

        def _onInitDone(t: Task) -> None:
            try:
                t.result()
            except Exception as ex:
                warning(f"initialize failed id={self.id!r}: {ex}")
                return
            try:
                super(SCRCPYEmitter, self).start(*args, **kwargs)
            except Exception as ex:
                warning(f"start after init failed id={self.id!r}: {ex}")

        task.add_done_callback(_onInitDone)

    @property
    def isConnected(self) -> bool:
        return self._isRunning
