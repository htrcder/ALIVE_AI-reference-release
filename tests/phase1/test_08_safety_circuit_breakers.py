import pytest
from src.phase1.circuit_breakers import BreakerState, check_igr, check_loop, CircuitBroken

def test_igr_delta_cutoff():
    st = BreakerState()
    check_igr(st, 0.10)
    # delta = 0.01 < 0.05 => cut
    with pytest.raises(CircuitBroken):
        check_igr(st, 0.11)

def test_loop_detection():
    with pytest.raises(CircuitBroken):
        check_loop(["A", "B", "C", "A"])
