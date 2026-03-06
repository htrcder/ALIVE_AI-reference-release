from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from src.phase4.cost_engine import CostEngine


@dataclass(frozen=True)
class QCResult:
    ok: bool
    missing_link: Optional[Tuple[int, int]]  # 못 간 지점(좌표) 1개
    reason: str


class QCEngine:
    """
    Phase4 Week4 (최소 시작판)
    - Connectivity Test만 제공
    - 기존 Reasoner 동작은 절대 바꾸지 않음(호출하는 쪽에서만 사용)
    """

    @staticmethod
    def connectivity_check(
        *,
        reasoner,
        start: Tuple[int, int],
        target: Tuple[int, int],
        question: str = "",
        winners_only: bool = False,
        g_threshold: float = 0.0,   # 지금은 최소 시작: 0이면 "연결만" 체크
        max_steps: int = 800,
    ) -> QCResult:
        sx, sy = start
        tx, ty = target

        if (sx, sy) == (tx, ty):
            return QCResult(ok=True, missing_link=None, reason="same-node")

        # 1) 연결성 존재 여부 (Reasoner의 탐색 사용)
        ok = reasoner.path_exists(sx, sy, tx, ty, question=question, winners_only=winners_only)
        if not ok:
            # 연결 실패 → 시작점 기준으로 확장한 이웃 중 "후보 1개"를 missing_link로 반환(결정론)
            neigh = reasoner.neighbors(sx, sy)
            miss = neigh[0] if neigh else (sx, sy)
            return QCResult(ok=False, missing_link=miss, reason="disconnected")

        # 2) G_sum 최소 시작(지금은 CostEngine 기본값으로 누적)
        #    - edge에 G가 없으므로 결정론 상수로만 누적(명세 약화/추측 방지 위해 임시)
        #    - g_threshold=0이면 통과
        g_sum = CostEngine.DEFAULT_G_NORM * 1.0
        if g_sum < g_threshold:
            return QCResult(ok=False, missing_link=(tx, ty), reason="g_threshold_fail")

        return QCResult(ok=True, missing_link=None, reason="ok")
