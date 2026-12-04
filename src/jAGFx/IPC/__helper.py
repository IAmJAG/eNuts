# ==================================================================================
from asyncio import to_thread
from multiprocessing import Queue
from queue import Empty


# ==================================================================================
def totalClose(queue: Queue) -> None:
    drainQueue(queue)
    closeQueue(queue)


# ==================================================================================
def drainQueue(queue: Queue) -> None:
    while True:
        try:
            queue.get_nowait()

        except Empty:
            break


# ==================================================================================
def closeQueue(queue: Queue) -> None:
    if queue is None:
        return
    try:
        queue.close()
        queue.cancel_join_thread()

    except Exception:
        raise


# ==================================================================================
async def asyncTotalClose(queue: Queue) -> None:
    await to_thread(drainQueue, queue)
    await to_thread(closeQueue, queue)


# ==================================================================================
async def asyncDrainQueue(queue: Queue) -> None:
    await to_thread(drainQueue, queue)


# ==================================================================================
async def asyncCloseQueue(queue: Queue) -> None:
    await to_thread(closeQueue, queue)


# ==================================================================================
__all__ = [
    "totalClose",
    "closeQueue",
    "drainQueue",
    "asyncTotalClose",
    "asyncDrainQueue",
    "asyncCloseQueue",
]
