# src/phase1/correction.py
from __future__ import annotations

from dataclasses import dataclass

@dataclass
class CorrectionState:
    repairs_used: int = 0
    backtracks: int = 0

class UnknownAnswer(Exception):
    pass

def try_repair(state: CorrectionState, *, has_voi_gain: bool) -> None:
    """
    - 동일 쿼리에서 보정 시도 최대 2회
    - VoI(가치상승) 없으면 physical backtracking 카운트 증가
    - 2회 초과 시 UNKNOWN
    """
    if state.repairs_used >= 2:
        raise UnknownAnswer("MaxRepairs exceeded")

    state.repairs_used += 1

    if not has_voi_gain:
        state.backtracks += 1
