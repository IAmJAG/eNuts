# ==================================================================================
from __future__ import annotations

# ==================================================================================
from asyncio import Task
from collections.abc import Awaitable, Callable
from multiprocessing import Queue
from multiprocessing.synchronize import Event as syncEvent

# ==================================================================================
from fluxCore.configurations.scrcpy import SCRCPYConfig
from fluxCore.emitters import SCRCPYEmitter
from jAGFx.IPC.message import Handshake
from jAGFx.IPC.relay import beat, watcher
from jAGFx.types.interface.communication import iMessage

# ==================================================================================
Handler: type = Callable[[iMessage, syncEvent, Queue], Awaitable]
STREAMER_ID: str | None = None
scrcpy: SCRCPYEmitter | None = None
# ==================================================================================

# ==================================================================================
from .messages import startDeviceStream


# ==================================================================================
async def streamStarter(shutdownEvent: syncEvent, inQueue: Queue, outQueue: Queue, messageHandler: Handler, clientId: str | None = None):
    global STREAMER_ID
    STREAMER_ID = clientId
    await watcher(shutdownEvent, inQueue, outQueue, messageHandler, clientId=clientId)

# ==================================================================================
async def streamerMessageHandler(msg: iMessage, shutdownEvent: syncEvent, outQueue: Queue):
    if isinstance(msg, Handshake):
        verbose(f"Acknowleged [{msg.ownerId}]")
        createTask(beat, shutdownEvent, outQueue)

    if isinstance(msg, startDeviceStream):
        trace(f"Starting device stream for device [{msg.ownerId}]", color="red")
        task: Task = createTask(_initializeDevice, msg.payload)

async def _initializeDevice(options: SCRCPYConfig): 
    if STREAMER_ID is None: 
        raise ValueError("STREAMER_ID is not set. Cannot initialize device stream.")

    global scrcpy
    scrcpy = SCRCPYEmitter(serial=STREAMER_ID, options=options)
    
    
                
