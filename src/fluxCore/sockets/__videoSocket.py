# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import AbstractEventLoop
from socket import socket

# ==================================================================================
from ..packets import ImagePacket
from ..types.interface.packets import iImagePacket
from ..types.interface.sockets import iVideoSocket
from ..utilities import AsyncReadSingleFrame, ReadSingleFrame
from .__socket import SocketBase


# ==================================================================================
class VideoSocket(SocketBase, iVideoSocket):
    def __init__(self, sckt: socket,) -> None:
        super().__init__(sckt)

    async def asyncReceiveSingleFrame(self) -> iImagePacket:
        result = await AsyncReadSingleFrame(self._socket, self._loop)
        if result is None: 
            raise ConnectionError("Video stream closed or broken")

        try:            
            pts, isConfig, isKeyFrame, payload = result
            return ImagePacket(payload, pts, isConfig, isKeyFrame)
        
        except KeyError as ex:
            raise ex

        except Exception as ex:
            raise ex
            

    def receiveSingleFrame(self) -> iImagePacket:
        result = ReadSingleFrame(self._socket)
        if result is None: raise ConnectionError("Video stream closed or broken")
        pts, isConfig, isKeyFrame, payload = result
        return ImagePacket(payload, pts, isConfig, isKeyFrame)
