# ====================================================================================================
from __future__ import annotations

# ====================================================================================================
from asyncio import CancelledError, Task, wait_for
from asyncio import Queue as asyncioQueue
from asyncio import sleep as asyncSleep
from multiprocessing import Process, Queue
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event as syncEvent
from socket import socket

# ====================================================================================================
from adbutils import AdbConnection, AdbDevice
from av import InvalidDataError, VideoCodecContext
from numpy import ndarray

# ====================================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from fluxCore.device import SCRCPY
from fluxCore.sockets import ControlSocket, VideoSocket
from fluxCore.types.interface.action import iAndroidAction
from fluxCore.types.interface.configuration.scrcpy import iSCRCPYConfig
from fluxCore.types.interface.device import iDevice, iSCRCPY
from fluxCore.types.interface.packets import iImagePacket
from fluxCore.types.interface.sockets import iControlSocket, iVideoSocket
from jAGFx.IPC.cache.cacheBytes import BytesCacheManager
from jAGFx.IPC.cache.messages import SlotStateChanged
from jAGFx.IPC.message import Error, Handshake
from jAGFx.IPC.relay import MESSAGE_HANDLER_MAP, Client
from jAGFx.types import eSharedMemoryState
from jAGFx.types.interface.communication.buffer import iSharedMemoryManager
from jAGFx.types.interface.communication.messages import iMessage
from jAGFx.types.interface.communication.relay import iProxy
from utilities.asyncADB import ADBDevice

# ====================================================================================================
from ....types.interface.services import iStreamer
from ...serviceMessasges.streamer import (
    DeviceStreamInitialized,
    DeviceStreamStarted,
    DeviceStreamStopped,
    InputEvent,
)
from ...serviceMessasges.tensor import FinishedDecoding
from .__exceptions import DeviceUnavailableException, SCRCPYServerDepoymentException
from .__scrcpyUtils import deployServer, getSCRCPYADBSocket
from .__streamerProxy import StreamerProxy

# ====================================================================================================
C_METADATA_TIMEOUT_S: float = 15.0
C_ACTION_QUEUE_MAXSIZE: int = 256
# ====================================================================================================

# ====================================================================================================
class Streamer(iStreamer, Client, SCRCPY):
    def __init__(
        self, clientId: str, shutdownEvent: syncEvent, 
        inQueue: Queue, outQueue: Queue, serverQueue: Queue,
        cfg: iSCRCPYConfig | None = None
    ):
        debug("ENTER")
        Client.__init__(self, clientId, shutdownEvent, inQueue, outQueue)
        SCRCPY.__init__(self, serial=clientId)

        self._options: iSCRCPYConfig = cfg or SCRCPYConfig()
        self._vSocket: iVideoSocket | None = None
        self._cSocket: iControlSocket | None = None
        self._streamServer: AdbConnection | None = None
        self._codecContext: VideoCodecContext | None = None
        self._serverQueue: Queue = serverQueue
        
        self._codec: str | None = None
        self._memoryManager: BytesCacheManager | None = None
        
        # Per-device action queue for ordered, non-blocking execution
        self._actionQueue: asyncioQueue = asyncioQueue(maxsize=C_ACTION_QUEUE_MAXSIZE)
        self._actionWorkerTask: Task | None = None

        MESSAGE_HANDLER_MAP[DeviceStreamInitialized] = self._deviceStreamInitialized
        MESSAGE_HANDLER_MAP[FinishedDecoding] = self._finishDecoding
        MESSAGE_HANDLER_MAP[SlotStateChanged] = self._slotStateChanged
        MESSAGE_HANDLER_MAP[InputEvent] = self._inputEvent
        debug("EXIT")

    @classmethod
    def createProxy(
        cls, clientId: str, process: Process, shutdownEvent: syncEvent,
        inQueue: Queue, outQueue: Queue
    ) -> iProxy:
        return StreamerProxy(clientId, process, shutdownEvent, outQueue, inQueue)
    
    #region [SCRCPY]
    async def _initialize(self):
        verbose(f"ENTER id={self.clientId!r} ")
        device: AdbDevice = await ADBDevice(self.clientId)

        if device is None:
            verbose(f"Device {self.clientId} not found.")
            err: Error = Error(
                message=f"Device {self.clientId} not found.",
                inner=DeviceUnavailableException(self.clientId),
            )
            await self.dispatch(err)
            raise DeviceUnavailableException(self.clientId)

        cfg: iSCRCPYConfig = self._options
        tunnelForward: bool = bool(cfg.tunnelForward)
        wantControl: bool = bool(cfg.control)

        streamServer: AdbConnection = await deployServer(device, cfg, 3000)
        if streamServer is None:
            verbose(f"{self.clientId} stream deploy server failed.")
            err: Error = Error(
                message=f"{self.clientId} stream deploy server failed.",
                inner=SCRCPYServerDepoymentException(self.clientId),
            )
            await self.dispatch(err)
            raise SCRCPYServerDepoymentException(self.clientId)

        verbose(f"Initialize {self.clientId} Streamer")
                
        await asyncSleep(0.05)
        try:
            vSCKT: socket = await getSCRCPYADBSocket(device, cfg.scid, 3000)
            self._vSocket = VideoSocket(vSCKT)
            verbose(f"initialize video socket id={self.clientId!r} ok")

            if wantControl:                
                cSCKT: socket = await getSCRCPYADBSocket(device, cfg.scid, 3000)                
                self._cSocket = ControlSocket(cSCKT)
                verbose(f"initialize control socket id={self.clientId!r} ok")

            await self._updateMetadata(self._vSocket, tunnelForward=tunnelForward)

            self._streamServer = streamServer

        except Exception as ex:            
            err: Error = Error("Socket initialization failed", inner=ex, ownerId=self.clientId)
            await self.dispatch(err)
            raise 

    async def _updateMetadata(
        self, sckt: iVideoSocket, timeout: float = C_METADATA_TIMEOUT_S, tunnelForward: bool = True
    ) -> None:        
        verbose(f"metadata begin id={self.clientId!r} timeout={timeout:.1f}s tunnelForward={tunnelForward}")
        try:
            if tunnelForward:
                dummy = await self._recvExact(sckt, 1, "dummy", timeout)
                verbose(f"metadata dummy id={self.clientId!r} byte={dummy[0]!r}")

            deviceName: bytes = await self._recvExact(sckt, 64, "deviceName", timeout)
            if deviceName and deviceName[0] == 0x00:
                deviceName = deviceName[1:] + await self._recvExact(sckt, 1, "deviceName.pad", timeout)

            codecIdRaw: bytes = await self._recvExact(sckt, 4, "codecId", timeout)
            widthRaw: bytes = await self._recvExact(sckt, 4, "width", timeout)
            heightRaw: bytes = await self._recvExact(sckt, 4, "height", timeout)

        except ConnectionError as ex:
            err: Error = Error(f"[{self.clientId}] socket or metadata failure", inner=ex)
            await self.dispatch(err)
            raise

        codecId: str = (codecIdRaw.decode("ascii", errors="replace").strip("\x00") or "h264")
        width: int = int.from_bytes(widthRaw, "big")
        height: int = int.from_bytes(heightRaw, "big")
        name: str = deviceName.split(b"\x00", 1)[0].decode("utf-8", errors="replace")
        
        self._name = name

        self.update(codecId=codecId, width=width, height=height)
        headerBytes = (1 if tunnelForward else 0) + len(deviceName) + 12
        verbose(
            f"metadata :\n"
            f"\tid={self.clientId!r}\n"
            f"\tname={name!r}\n"
            f"\tcodec={codecId!r}\n"
            f"\tdimension={width}x{height}\n"
            f"\theader={headerBytes}B"
        )

        device: iSCRCPY = self.toSCRCPY(self)
        await device._updateInfo(["width", "height", "model", "manufacturer", "name"])
        await self.serverDispatch(DeviceStreamInitialized(device=device, ownerId=self.clientId))        

    @classmethod
    def toSCRCPY(cls, streamer: iStreamer) -> iSCRCPY:
        return cls.toDevice(streamer)

    @classmethod
    def toDevice(self, device: iDevice | iSCRCPY) -> iDevice | None:
        scrcpy: SCRCPY = SCRCPY(serial=str(device.id))
        if isinstance(device, iSCRCPY):
            scrcpy.update(
                device.name,
                device.width,
                device.height,
                device.codecId,
                device.manufacturer,
                device.model,
            )
        return scrcpy

    async def _recvExact(self, sckt: iVideoSocket, numBytes: int, phase: str, timeout: float) -> bytes:
        try:
            return await wait_for(sckt.receive(numBytes), timeout=timeout)
        
        except TimeoutError as ex:
            raise ConnectionError(
                f"metadata {phase}: timed out after {timeout:.1f}s "
                f"waiting for {numBytes}B id={self.clientId!r} "
                f"(scrcpy server did not write the expected header; inspect device/encoder)"
            ) from ex

    async def serverDispatch(self, message: iMessage, own: bool = True):
        if own: message.ownerId = self.clientId
        self._serverQueue.put(message)

    async def _worker(self):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        sckt: iVideoSocket = self._vSocket
        if sckt is None:
            ex: Exception = Exception("Video socket not define")
            err: Error = Error("Video socket not define", inner=ex)
            await self.dispatch(err)
            raise ex
        
        try:
            clientId: str = self.clientId
            await self.dispatch(DeviceStreamStarted(ownerId=clientId))            
            memManager: iSharedMemoryManager = BytesCacheManager(
                self.clientId, 16, max(int(self.width) * int(self.height) * 3, 1024), 0.05, 10, 0.8, self.serverDispatch                
            )
            self._memoryManager = memManager
            while not isShuttingdown():
                try:
                    frame: iImagePacket = await sckt.asyncReceiveSingleFrame()
            
                    # trace(
                    #     f"frame id={self.id!r} bytes={len(frame.payload)} "
                    #     f"config={frame.isConfig} key={frame.isKeyFrame} "
                    # )

                    await memManager.write(frame.toBytes())

                except CancelledError:                    
                    raise

                except InvalidDataError:
                    await asyncWait(0)
                    continue

                except Exception as ex:
                    err: Error = Error(message="Worker failed", inner=ex)
                    await self.dispatch(err)
                    raise

                await asyncWait(0)

        finally:
            await self.dispatch(DeviceStreamStopped(device=clientId, ownerId=clientId))            
    #endregion

    #region [MESSAGE HANDLERS]
    async def _handshake(self, message: Handshake):        
        verbose(
            f"ENTER id={self.clientId!r} msgId={message.messageId!s} "
            f"payload={message.payload!r} "
        )

        hsTask: Task = createTask(super()._handshake, message)
        try:
            createTask(self._initialize)
            verbose(f"scheduled _initialize id={self.clientId!r} ")
            return await hsTask

        except Exception as ex:  # noqa: BLE001
            error("Failed to initialzie SCRCPY", ex)

    async def _deviceStreamInitialized(self, message: DeviceStreamInitialized):
        verbose(f"_deviceStreamInitialized ENTER id={self.clientId!r} ")
        if message.payload == "ECHO":            
            createTask(self._worker)
            # Start the action worker for this device
            self._actionWorkerTask = createTask(self._actionWorker)
        return True

    async def _finishDecoding(self, message: FinishedDecoding):
        debug(f"FINISH DECODING... {message.SharedMemoryName}")
        self._memoryManager.slots[message.SharedMemoryName].state = eSharedMemoryState.READY        
        return True

    async def _slotStateChanged(self, message: SlotStateChanged):
        await self.serverDispatch(message, own=False)
        return True

    async def _inputEvent(self, message: InputEvent) -> bool:
        if message.ownerId != self.clientId:
            error(f"InputEvent owner mismatch: expected {self.clientId}, got {message.ownerId}")
            return False

        try:
            self._actionQueue.put_nowait(message)

        except Exception as ex:
            error(f"Action queue full for device {self.clientId}, dropping input event", ex)
            return False

        await self.serverDispatch(message)
        return True

    async def _actionWorker(self):
        def isShuttingdown() -> bool: ...
        isShuttingdown = self._shutdownEvent.is_set

        verbose(f"Action worker started for {self.clientId}")
        actionQueue: asyncioQueue = self._actionQueue
        cSocket: iControlSocket = self._cSocket
        if cSocket is None: 
            raise Exception("Unable to acquire control socket...")
        
        try:
            while not isShuttingdown():
                try:
                    message: InputEvent = await actionQueue.get()
                    action: iAndroidAction = message.action
                    
                    # Update action with current device resolution before execution
                    if hasattr(action, 'updateResolution'):
                        action.updateResolution(self.width, self.height)
                    
                    # Execute action against control socket
                    await action.execute(cSocket)
                    actionQueue.task_done()
                    
                except CancelledError: break
                except Exception as ex:
                    error(f"Action worker error for {self.clientId}", ex)
                    
        finally:
            
            verbose(f"Action worker draining queue for {self.clientId}")
            while not actionQueue.empty():
                try:
                    message, action = actionQueue.get_nowait()
                    if hasattr(action, 'updateResolution'):
                        action.updateResolution(self.width, self.height)

                    await action.execute(cSocket)
                    actionQueue.task_done()

                except Exception:
                    break
            verbose(f"Action worker stopped for {self.clientId}")
    #endregion
    
# ====================================================================================================
__all__ = ["Streamer"]

