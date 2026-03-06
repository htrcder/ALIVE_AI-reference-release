# src/phase1/divergence.py
from __future__ import annotations

from dataclasses import dataclass

MAX_LOOPS_HARD = 10

@dataclass
class DivergenceState:
    score: float = 0.0
    focus_node: str | None = None

def add_signal(state: DivergenceState, *, node_id: str, weight: float) -> None:
    """
    모순 신호 누적.
    임계치 넘으면 focus_node를 고정한다(최초 트리거 노드).
    """
    state.score += float(weight)
    if state.focus_node is None and state.score >= 1.0:
        state.focus_node = node_id

def apply_deepening(max_loops: int, state: DivergenceState) -> int:
    """
    divergence 임계치(>=1.0)면 +2 loops, 단 MAX_LOOPS_HARD=10 clamp.
    """
    if state.score >= 1.0:
        max_loops += 2
    if max_loops > MAX_LOOPS_HARD:
        max_loops = MAX_LOOPS_HARD
    return max_loops
