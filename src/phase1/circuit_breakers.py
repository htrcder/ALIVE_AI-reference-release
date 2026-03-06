# src/phase1/circuit_breakers.py
from __future__ import annotations

from dataclasses import dataclass

@dataclass
class BreakerState:
    last_igr: float | None = None
    loop_hits: int = 0

class CircuitBroken(Exception):
    pass

def check_igr(state: BreakerState, igr: float, *, min_delta: float = 0.05) -> None:
    """
    ΔIGR < 0.05이면 cut-off (명세)
    """
    igr = float(igr)
    if state.last_igr is None:
        state.last_igr = igr
        return
    if (igr - state.last_igr) < min_delta:
        raise CircuitBroken("IGR delta too small")
    state.last_igr = igr

def check_loop(path: list[str]) -> None:
    """
    A->B->C->A 같은 순환이 감지되면 즉시 탈출(명세)
    단순: path 내 중복 노드가 생기면 loop로 판단
    """
    seen = set()
    for n in path:
        if n in seen:
            raise CircuitBroken("Loop detected")
        seen.add(n)
