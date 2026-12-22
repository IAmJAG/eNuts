# ==================================================================================
# .test/policy/gameObject/unit/test_operational.py
# ==================================================================================
# Unit tests for operational failure tracking, warning reporting, and threshold
# halt behavior.
# ==================================================================================
from __future__ import annotations

from unittest.mock import patch

import pytest

from fluxCore.policy.gameObject.__exceptions import (
    GameObjectHaltedError,
    GameObjectInferenceError,
)
from fluxCore.policy.gameObject.__operational import OperationalTracker


def test_tracker_initial_count_zero():
    t = OperationalTracker(threshold=3)
    assert t.failureCount == 0
    assert not t.isHalted


def test_record_success_no_failures_no_change():
    t = OperationalTracker(threshold=3)
    t.recordSuccess()
    assert t.failureCount == 0


def test_record_failure_increments_counter():
    t = OperationalTracker(threshold=10)
    exc = RuntimeError("boom")
    t.recordFailure(exc)
    assert t.failureCount == 1
    assert not t.isHalted


def test_multiple_consecutive_failures_increment():
    t = OperationalTracker(threshold=10)
    for _ in range(5):
        t.recordFailure(RuntimeError("boom"))
    assert t.failureCount == 5


def test_success_after_failure_decrements_by_one():
    t = OperationalTracker(threshold=10)
    t.recordFailure(RuntimeError("boom"))
    t.recordFailure(RuntimeError("boom"))
    assert t.failureCount == 2
    t.recordSuccess()
    assert t.failureCount == 1


def test_counter_never_below_zero():
    t = OperationalTracker(threshold=10)
    t.recordSuccess()  # no failures, stays at 0
    assert t.failureCount == 0
    t.recordFailure(RuntimeError("boom"))
    assert t.failureCount == 1
    t.recordSuccess()
    t.recordSuccess()
    assert t.failureCount == 0


def test_warning_emitted_on_failure():
    t = OperationalTracker(threshold=10)
    exc = RuntimeError("simulated failure")
    with patch("fluxCore.policy.gameObject.__operational.warning") as mock_warn:
        t.recordFailure(exc)
        mock_warn.assert_called_once()
        # The original exception is passed via err=.
        _, kwargs = mock_warn.call_args
        assert kwargs.get("err") is exc


def test_warning_emitted_for_threshold_reaching_failure():
    t = OperationalTracker(threshold=1)
    exc = RuntimeError("threshold failure")
    with patch("fluxCore.policy.gameObject.__operational.warning") as mock_warn:
        with pytest.raises(GameObjectHaltedError):
            t.recordFailure(exc)
        mock_warn.assert_called_once()
        _, kwargs = mock_warn.call_args
        assert kwargs.get("err") is exc


def test_threshold_halt_preserves_cause():
    t = OperationalTracker(threshold=1)
    original = RuntimeError("original failure")
    with pytest.raises(GameObjectHaltedError) as excinfo:
        t.recordFailure(original)
    assert excinfo.value.__cause__ is original


def test_check_halted_after_threshold():
    t = OperationalTracker(threshold=1)
    t.recordFailure(RuntimeError("boom"))
    assert t.isHalted
    with pytest.raises(GameObjectHaltedError):
        t.checkHalted()


def test_continues_below_threshold():
    t = OperationalTracker(threshold=3)
    for _ in range(2):
        t.recordFailure(RuntimeError("boom"))
    assert not t.isHalted
    t.checkHalted()  # should not raise


def test_processing_stops_after_halt():
    t = OperationalTracker(threshold=2)
    t.recordFailure(RuntimeError("boom"))
    t.recordFailure(RuntimeError("boom"))  # reaches threshold
    assert t.isHalted
    with pytest.raises(GameObjectHaltedError):
        t.checkHalted()


def test_reset_clears_halt():
    t = OperationalTracker(threshold=1)
    t.recordFailure(RuntimeError("boom"))
    assert t.isHalted
    t.reset()
    assert not t.isHalted
    assert t.failureCount == 0
