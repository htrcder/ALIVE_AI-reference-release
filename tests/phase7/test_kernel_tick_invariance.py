from __future__ import annotations

import time

from src.phase7.kernel import Kernel


def test_kernel_tick_invariance():
    """
    Kernel tick은 10ms 고정 (±1ms drift 허용)
    """
    k = Kernel()

    t0 = time.perf_counter()
    k._tick()
    t1 = time.perf_counter()

    elapsed_ms = (t1 - t0) * 1000
    assert 9 <= elapsed_ms <= 11
