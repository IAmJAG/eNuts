# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import AbstractEventLoop
from socket import socket

# ==================================================================================
from ..packets import TensorPacket
from ..types.interface.packets import iImagePacket
from ..types.interface.sockets import iVideoSocket
from ..utilities import AsyncReadSingleFrame, ReadSingleFrame
from .__socket import SocketBase


# ==================================================================================
class VideoSocket(SocketBase, iVideoSocket):
    def __init__(
        self, sckt: socket, packetType: type[iImagePacket] = TensorPacket,
    ) -> None:
        super().__init__(sckt)
        self._packetType: type[iImagePacket] = packetType

    async def asyncReceiveSingleFrame(self) -> iImagePacket:
        lResult = await AsyncReadSingleFrame(self._socket, self._loop)
        if lResult is None: raise ConnectionError("Video stream closed or broken")
        pts, isConfig, isKeyFrame, payload = lResult
        return self._packetType(payload, pts, isConfig, isKeyFrame)

    def receiveSingleFrame(self) -> iImagePacket:
        lResult = ReadSingleFrame(self._socket)
        if lResult is None: raise ConnectionError("Video stream closed or broken")
        pts, isConfig, isKeyFrame, payload = lResult
        return self._packetType(payload, pts, isConfig, isKeyFrame)
