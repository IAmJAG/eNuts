# ==================================================================================
# Test for streamer image-throttle optimizations.
#
# Each test class targets one independently testable change:
#   1. cacheManagerBase honors requested capacity as a floor (not a ceiling).
#   2. StreamerProxy ACKs the shared-memory slot BEFORE raising FRAME
#      (decouples slot reuse from consumer delivery).
#   3. KGRecorder drops stale frames (latest-frame-only) via sequence tracking.
#   4. letterBox promotes a 3D (HxWxC) image to a 4D batch.
#   5. GameObjectCore.infer promotes a 3D frame to a batch before letterBox.
#   6. TensorServerClient pre-sizes the NDArrayCacheManager from device dims.
#
# Run with:  python -m pytest .test/streamer_throttle/
# ==================================================================================
import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
import numpy as np
import uuid
import asyncio


# ------------------------------------------------------------------------------
# Test 1: cacheManagerBase capacity floor (pre-sized segments honored)
# ------------------------------------------------------------------------------
class TestCacheManagerCapacityFloor:
    """Requested initial capacity must be honored as a floor, not a ceiling."""

    def _new_mgr(self, capacity):
        from jAGFx.IPC.cache.cacheBytes import BytesCacheManager
        # Unique clientId per call avoids Windows named shared-memory collisions
        # across repeated test runs (segments persist until unlinked/reboot).
        return BytesCacheManager(f"cap-{uuid.uuid4().hex}", 16, capacity, 0.05, 10, 0.8, lambda m: None)

    def test_requested_capacity_above_minimum_is_kept(self):
        mgr = self._new_mgr(2000)
        # 2000B request -> previously capped at MINIMUM_CAPACITY (256) via min();
        # now kept as floor via max().
        assert mgr.capacity == 2000, f"Expected capacity 2000, got {mgr.capacity}"

    def test_requested_capacity_below_minimum_uses_floor(self):
        mgr = self._new_mgr(100)
        from jAGFx.IPC.cache.__cacheManagerBase import MINIMUM_CAPACITY
        assert mgr.capacity == MINIMUM_CAPACITY, \
            f"Expected floor {MINIMUM_CAPACITY}, got {mgr.capacity}"

    def test_frame_sized_capacity_matches_width_height_3(self):
        width, height = 640, 480
        expected = width * height * 3
        mgr = self._new_mgr(expected)
        assert mgr.capacity == expected


# ------------------------------------------------------------------------------
# Test 2: StreamerProxy decouples slot ACK from FRAME delivery
# ------------------------------------------------------------------------------
class TestStreamerProxyAckBeforeFrame:
    """_slotUpdated must release the slot (READY + SlotStateChanged) before
    raising FRAME, so the writer is not blocked by the consumer."""

    def _make_proxy(self):
        from eNuts.services.relays.streamer.__streamerProxy import StreamerProxy
        proxy = StreamerProxy.__new__(StreamerProxy)
        proxy._probesMask = 1
        proxy._suppressEvent = False
        proxy._callbacks = {}
        proxy._frameSeq = 0
        # width/height are read-only properties backed by _width/_height;
        # set the backing fields directly (we bypass __init__).
        object.__setattr__(proxy, "_width", 640)
        object.__setattr__(proxy, "_height", 480)
        proxy.dispatch = AsyncMock()
        return proxy

    def test_slot_acked_before_frame_raised(self):
        from jAGFx.types import eSharedMemoryState
        from jAGFx.IPC.cache.messages import SlotStateChanged

        proxy = self._make_proxy()
        order = []

        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.return_value = b"\x00" * (640 * 480 * 3)
        slot.state = None

        def frame_cb(streamer, frame, seq):
            order.append("frame")

        proxy._callbacks["FRAME"] = [frame_cb]

        async def dispatch(msg):
            order.append("ack")
            assert isinstance(msg, SlotStateChanged)
            assert slot.state == eSharedMemoryState.READY

        proxy.dispatch = dispatch

        asyncio.run(proxy._slotUpdated(
            type("Msg", (), {"slot": slot, "ownerId": "dev-1", "deviceId": "dev-1"})()
        ))

        assert order == ["ack", "frame"], f"Expected ACK before FRAME, got {order}"
        assert slot.state == eSharedMemoryState.READY
        assert proxy._frameSeq == 1

    def test_frame_is_owned_ndarray_with_right_shape(self):
        proxy = self._make_proxy()
        received = {}

        def frame_cb(streamer, frame, seq):
            received["frame"] = frame
            received["seq"] = seq

        proxy._callbacks["FRAME"] = [frame_cb]

        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.return_value = b"\x00" * (640 * 480 * 3)
        slot.state = None

        async def dispatch(msg):
            pass

        proxy.dispatch = dispatch

        asyncio.run(proxy._slotUpdated(
            type("Msg", (), {"slot": slot, "ownerId": "dev-1", "deviceId": "dev-1"})()
        ))

        frame = received["frame"]
        assert isinstance(frame, np.ndarray)
        assert frame.shape == (480, 640, 3)
        assert frame.flags.writeable
        assert received["seq"] == 1

    def test_slot_read_returns_ndarray_is_copied(self):
        """NDArrayCacheSlot.read() returns an ndarray view onto shared memory;
        the proxy must copy it before releasing the slot."""
        proxy = self._make_proxy()
        received = {}

        def frame_cb(streamer, frame, seq):
            received["frame"] = frame

        proxy._callbacks["FRAME"] = [frame_cb]

        ndarray_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        ndarray_frame[:] = 42

        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.return_value = ndarray_frame
        slot.state = None

        async def dispatch(msg):
            pass

        proxy.dispatch = dispatch

        asyncio.run(proxy._slotUpdated(
            type("Msg", (), {"slot": slot, "ownerId": "dev-1", "deviceId": "dev-1"})()
        ))

        frame = received["frame"]
        assert isinstance(frame, np.ndarray)
        assert frame.shape == (480, 640, 3)
        assert np.all(frame == 42)
        # The copy must be independent: mutating the original must not affect it
        ndarray_frame[:] = 0
        assert np.all(received["frame"] == 42)

    def test_read_failure_still_acks_slot(self):
        from jAGFx.types import eSharedMemoryState

        proxy = self._make_proxy()
        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.side_effect = OSError("corrupt segment")
        slot.state = None

        acked = []
        async def dispatch(msg):
            acked.append(msg)

        proxy.dispatch = dispatch

        with pytest.raises(OSError):
            asyncio.run(proxy._slotUpdated(
                type("Msg", (), {"slot": slot, "ownerId": "dev-1", "deviceId": "dev-1"})()
            ))

        assert slot.state == eSharedMemoryState.READY
        assert len(acked) == 1


# ------------------------------------------------------------------------------
# Test 3: KGRecorder latest-frame-only stale drop
# ------------------------------------------------------------------------------
class TestKGRecorderStaleDrop:
    """_onFrame must ignore frames whose sequence is not newer than the last
    consumed one, preventing backlog on the shared-memory writer."""

    def _make_recorder(self):
        # Build a minimal object exposing the attributes _onFrame touches,
        # without constructing the full Qt widget tree.
        from threading import Lock

        recorder = Mock()
        recorder._currentStreamer = "streamer-1"
        recorder._lastFrameSeq = 0
        recorder._frameMailboxLock = Lock()
        recorder._latestFrame = None
        recorder._latestFrameNdarray = None
        recorder._cmdScrSht = Mock()
        emitted = []
        recorder.frameReady = Mock()
        recorder.frameReady.emit = lambda *a, **k: emitted.append("frameReady")
        return recorder, emitted

    def test_newer_frame_accepted_and_seq_advances(self):
        recorder, emitted = self._make_recorder()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        from eNuts.UI.pages.__kgRecorder import KGRecorder
        KGRecorder._onFrame(recorder, "streamer-1", frame, seq=5)

        assert recorder._lastFrameSeq == 5
        assert recorder._latestFrameNdarray is frame
        assert emitted == ["frameReady"]

    def test_stale_frame_dropped(self):
        recorder, emitted = self._make_recorder()
        recorder._lastFrameSeq = 10
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        from eNuts.UI.pages.__kgRecorder import KGRecorder
        KGRecorder._onFrame(recorder, "streamer-1", frame, seq=5)

        assert recorder._lastFrameSeq == 10  # unchanged
        assert recorder._latestFrame is None
        assert emitted == []

    def test_wrong_streamer_ignored(self):
        recorder, emitted = self._make_recorder()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        from eNuts.UI.pages.__kgRecorder import KGRecorder
        KGRecorder._onFrame(recorder, "other-streamer", frame, seq=5)

        assert recorder._lastFrameSeq == 0
        assert emitted == []


# ------------------------------------------------------------------------------
# Test 4: letterBox promotes 3D (HxWxC) to 4D (NxHxWxC)
# ------------------------------------------------------------------------------
class TestLetterBoxBatchDim:
    def test_3d_input_promoted_to_batch_of_one(self):
        import torch
        from fluxCore.policy.transformers.__letterBox import letterBox

        img = torch.zeros((480, 640, 3), dtype=torch.uint8)
        out = letterBox(img)
        assert out.ndim == 4
        assert out.shape[0] == 1

    def test_4d_input_unchanged_batch_dim(self):
        import torch
        from fluxCore.policy.transformers.__letterBox import letterBox

        batch = torch.zeros((2, 480, 640, 3), dtype=torch.uint8)
        out = letterBox(batch)
        assert out.ndim == 4
        assert out.shape[0] == 2


# ------------------------------------------------------------------------------
# Test 5: GameObjectCore.infer promotes 3D frame to batch
# ------------------------------------------------------------------------------
class TestGameObjectCoreInferBatchDim:
    def test_infer_promotes_3d_frame_to_4d_before_letterbox(self):
        import torch
        from unittest.mock import Mock
        from fluxCore.policy.gameObject.__gameObjectCore import GameObjectCore

        # Bypass __init__ (which loads YOLO) to keep the test hermetic.
        core = GameObjectCore.__new__(GameObjectCore)
        core._device = torch.device("cpu")

        seen = {}

        def fake_letterbox(images, **kwargs):
            seen["ndim"] = images.ndim
            seen["shape0"] = int(images.shape[0])
            return torch.zeros((1, 3, 384, 640))

        with patch(
            "fluxCore.policy.gameObject.__gameObjectCore.letterBox",
            side_effect=fake_letterbox,
        ), patch.object(GameObjectCore, "classes", property(lambda self: 1)):
            core._module = Mock(return_value=torch.zeros((1, 5, 100)))
            frame3d = torch.zeros((480, 640, 3), dtype=torch.float32)
            core.infer(frame3d)

            assert seen["ndim"] == 4, f"Expected 4D input to letterBox, got {seen['ndim']}D"
            assert seen["shape0"] == 1


# ------------------------------------------------------------------------------
# Test 6: TensorServerClient pre-sizes NDArrayCacheManager from device dims
# ------------------------------------------------------------------------------
class TestTensorClientPreSizedCapacity:
    def test_device_stream_initialized_stores_dims(self):
        from eNuts.services.relays.tensorService.__tensorClient import TensorServerClient

        client = TensorServerClient.__new__(TensorServerClient)
        client._slotQueues = {}
        client._codecs = {}
        client._dims = {}
        client.dispatch = AsyncMock()

        # createTask is injected as a builtin by __monkeyPatch at runtime.
        # Inject a mock here so _deviceStreamInitialized can call it.
        import builtins
        builtins.createTask = Mock(return_value=Mock())

        device = Mock()
        device.codecId = "h264"
        device.width = 1280
        device.height = 720

        asyncio.run(client._deviceStreamInitialized(
            type("Msg", (), {"payload": device, "ownerId": "dev-1"})()
        ))

        assert client._dims["dev-1"] == (1280, 720)

    def test_ndarray_manager_capacity_is_frame_sized(self):
        from jAGFx.IPC.cache.cacheNDArray import NDArrayCacheManager

        width, height = 640, 480
        expected = max(width * height * 3, 1024)
        mgr = NDArrayCacheManager(f"nd-{uuid.uuid4().hex}", 16, expected, 0.05, 10, 0.8, lambda m: None)
        assert mgr.capacity == expected
        assert mgr.capacity >= width * height * 3
