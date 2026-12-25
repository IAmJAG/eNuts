# ==================================================================================
# Test for streamer image-throttle optimizations.
#
# Each test class targets one independently testable change:
#   1. cacheManagerBase honors requested capacity as a floor (not a ceiling).
#   2. StreamerProxy _slotUpdated schedules _process_frame as a task (non-blocking
#      handler) so the proxy can keep up with incoming SlotUpdated messages.
#   3. StreamerProxy _process_frame copies the frame out of shared memory, releases
#      the slot immediately after the copy, then delivers FRAME from the task.
#   4. KGRecorder _onFrame takes ownership via QImage.copy() before the slot is
#      reused by the writer (no frame dropping, no seq tracking).
#   5. letterBox promotes a 3D (HxWxC) image to a 4D batch.
#   6. GameObjectCore.infer promotes a 3D frame to a batch before letterBox.
#   7. TensorServerClient pre-sizes the NDArrayCacheManager from device dims.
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
        return BytesCacheManager(f"cap-{uuid.uuid4().hex}", 16, capacity, 0.05, 10, 0.8, lambda m: None)

    def test_requested_capacity_above_minimum_is_kept(self):
        mgr = self._new_mgr(2000)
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
# Test 2: StreamerProxy _slotUpdated schedules _process_frame (non-blocking)
# ------------------------------------------------------------------------------
class TestStreamerProxyNonBlockingHandler:
    """_slotUpdated must return immediately by delegating to _process_frame
    as a background task, so the proxy's message loop is never blocked."""

    def _make_proxy(self):
        from eNuts.services.relays.streamer.__streamerProxy import StreamerProxy
        proxy = StreamerProxy.__new__(StreamerProxy)
        proxy._probesMask = 1
        proxy._suppressEvent = False
        proxy._callbacks = {}
        object.__setattr__(proxy, "_width", 640)
        object.__setattr__(proxy, "_height", 480)
        proxy.dispatch = AsyncMock()
        return proxy

    def test_slot_updated_returns_immediately(self):
        """_slotUpdated must not await _process_frame; it schedules it via
        createTask and returns True immediately."""
        from eNuts.services.relays.streamer.__streamerProxy import StreamerProxy
        from jAGFx.IPC.cache.messages import SlotUpdated

        proxy = self._make_proxy()

        # createTask is injected as a builtin by __monkeyPatch at runtime.
        # Inject a mock here so _slotUpdated can call it.
        import builtins
        builtins.createTask = Mock()

        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.return_value = b"\x00" * (640 * 480 * 3)
        slot.state = None

        result = asyncio.run(proxy._slotUpdated(
            type("Msg", (), {"slot": slot, "ownerId": "dev-1", "deviceId": "dev-1"})()
        ))

        assert result is True
        builtins.createTask.assert_called_once()
        call_args = builtins.createTask.call_args
        assert call_args[0][1] is slot, "_process_frame must receive the slot as 2nd arg"
        assert call_args[0][3] == "dev-1", "_process_frame must receive ownerId as 4th arg"

    def test_slot_read_failure_still_acks_slot(self):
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
# Test 3: StreamerProxy _process_frame copies, releases slot, then delivers FRAME
# ------------------------------------------------------------------------------
class TestStreamerProxyProcessFrame:
    """_process_frame must: (a) copy frame from shared memory, (b) release the
    slot immediately after the copy, (c) deliver FRAME from the task context."""

    def _make_proxy(self):
        from eNuts.services.relays.streamer.__streamerProxy import StreamerProxy
        proxy = StreamerProxy.__new__(StreamerProxy)
        proxy._probesMask = 1
        proxy._suppressEvent = False
        proxy._callbacks = {}
        object.__setattr__(proxy, "_width", 640)
        object.__setattr__(proxy, "_height", 480)
        proxy.dispatch = AsyncMock()
        return proxy

    def test_process_frame_copies_and_releases_slot(self):
        from jAGFx.types import eSharedMemoryState

        proxy = self._make_proxy()
        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        ndarray_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        ndarray_frame[:] = 42
        slot.read.return_value = ndarray_frame
        slot.state = None

        received = {}
        def frame_cb(streamer, frame):
            received["frame"] = frame

        proxy._callbacks["FRAME"] = [frame_cb]

        dispatched = []
        async def dispatch(msg):
            dispatched.append(msg)

        proxy.dispatch = dispatch

        asyncio.run(proxy._process_frame(slot, ndarray_frame, "dev-1"))

        # Slot was released (READY + SlotStateChanged dispatched)
        assert slot.state == eSharedMemoryState.READY
        assert len(dispatched) == 1

        # FRAME was delivered with an independent copy
        frame = received["frame"]
        assert isinstance(frame, np.ndarray)
        assert frame.shape == (480, 640, 3)
        assert np.all(frame == 42)
        # Mutating the original must not affect the delivered copy
        ndarray_frame[:] = 0
        assert np.all(frame == 42)

    def test_process_frame_releases_slot_on_copy_error(self):
        from jAGFx.types import eSharedMemoryState

        proxy = self._make_proxy()
        slot = Mock()
        slot.name = f"slot-{uuid.uuid4().hex}"
        slot.read.return_value = b"\x00" * 100  # Wrong size -> _imageBytesToFrame raises
        slot.state = None

        dispatched = []
        async def dispatch(msg):
            dispatched.append(msg)

        proxy.dispatch = dispatch

        with pytest.raises(ValueError):
            asyncio.run(proxy._process_frame(slot, b"\x00" * 100, "dev-1"))

        # Even on error, slot must be released
        assert slot.state == eSharedMemoryState.READY
        assert len(dispatched) == 1


# ------------------------------------------------------------------------------
# Test 4: KGRecorder _onFrame takes ownership via QImage.copy() (no frame drop)
# ------------------------------------------------------------------------------
class TestKGRecorderFrameOwnership:
    """_onFrame must accept every frame (no seq-based dropping) and copy it via
    QImage.copy() so the shared-memory slot can be safely reused."""

    def _make_recorder(self):
        recorder = Mock()
        recorder._currentStreamer = "streamer-1"
        recorder._latestFrame = None
        recorder._cmdScrSht = Mock()
        emitted = []
        recorder.frameReady = Mock()
        recorder.frameReady.emit = lambda *a, **k: emitted.append("frameReady")
        return recorder, emitted

    def test_every_frame_accepted_no_drop(self):
        recorder, emitted = self._make_recorder()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = 42

        from eNuts.UI.pages.__kgRecorder import KGRecorder
        KGRecorder._onFrame(recorder, "streamer-1", frame)

        assert recorder._latestFrame is not None
        assert emitted == ["frameReady"]

    def test_wrong_streamer_ignored(self):
        recorder, emitted = self._make_recorder()
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        from eNuts.UI.pages.__kgRecorder import KGRecorder
        KGRecorder._onFrame(recorder, "other-streamer", frame)

        assert recorder._latestFrame is None
        assert emitted == []


# ------------------------------------------------------------------------------
# Test 5: letterBox promotes 3D (HxWxC) to 4D (NxHxWxC)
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
# Test 6: GameObjectCore.infer promotes 3D frame to batch
# ------------------------------------------------------------------------------
class TestGameObjectCoreInferBatchDim:
    def test_infer_promotes_3d_frame_to_4d_before_letterbox(self):
        import torch
        from unittest.mock import Mock
        from fluxCore.policy.gameObject.__gameObjectCore import GameObjectCore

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
# Test 7: TensorServerClient pre-sizes NDArrayCacheManager from device dims
# ------------------------------------------------------------------------------
class TestTensorClientPreSizedCapacity:
    def test_device_stream_initialized_stores_dims(self):
        from eNuts.services.relays.tensorService.__tensorClient import TensorServerClient

        client = TensorServerClient.__new__(TensorServerClient)
        client._slotQueues = {}
        client._codecs = {}
        client._dims = {}
        client.dispatch = AsyncMock()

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
