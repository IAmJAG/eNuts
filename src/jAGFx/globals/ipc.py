# ==================================================================================
# DEFAULTS
# ==================================================================================
MESSAGE_QUEUE_SIZE: int = 32
CLIENT_BEAT_EXPIRY: float = 2.0
CLIENT_BEAT_MARGIN: float = 1.0  # Margin large enough to absorb multiprocessing queue + to_thread + asyncio scheduling latency.
# ==================================================================================

__all__ = ["MESSAGE_QUEUE_SIZE", "CLIENT_BEAT_EXPIRY", "CLIENT_BEAT_MARGIN"]