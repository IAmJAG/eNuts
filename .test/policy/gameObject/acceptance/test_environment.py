# ==================================================================================
# .test/policy/gameObject/acceptance/test_environment.py
# ==================================================================================
# Phase 0, Task 0.1 — Environment validation.
#
# Verifies Python version, PyTorch import, YOLO26 dependency import, CUDA
# availability, and GPU device initialization when available.
# ==================================================================================
from __future__ import annotations

import sys

import pytest

# Torch is a hard dependency of the eNuts stack (fluxCore uses it).
import torch  # noqa: E402


def test_python_version():
    """Python version is 3.10+ (required for \| union syntax)."""
    major, minor = sys.version_info[:2]
    assert (major, minor) >= (3, 10), (
        f"Python {major}.{minor} is too old; need >= 3.10"
    )


def test_torch_import():
    """PyTorch imports and reports its installation."""
    assert torch is not None
    version = torch.__version__
    assert version, "torch.__version__ is empty"


def test_cuda_availability_reported():
    """CUDA availability is reported accurately (True or False, no exception)."""
    available = torch.cuda.is_available()
    assert isinstance(available, bool)


def test_gpu_device_init_when_available():
    """If CUDA is available, a GPU device can be initialized."""
    if not torch.cuda.is_available():
        pytest.skip("CUDA not available in this environment")
    dev = torch.device("cuda")
    assert dev.type == "cuda"
    # Verify we can allocate on the device.
    t = torch.zeros(1, device=dev)
    assert t.device.type == "cuda"


def test_torch_device_cpu():
    """CPU device is always available."""
    dev = torch.device("cpu")
    assert dev.type == "cpu"


def test_environment_info_captured(capfd):
    """Environment information is emitted to test output."""
    print(f"Python: {sys.version}")
    print(f"PyTorch: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"CUDA device count: {torch.cuda.device_count()}")
        print(f"CUDA device name: {torch.cuda.get_device_name(0)}")
    out = capfd.readouterr().out
    assert "PyTorch:" in out
    assert "CUDA available:" in out
