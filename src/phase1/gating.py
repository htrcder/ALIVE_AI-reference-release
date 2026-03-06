# src/phase1/gating.py
from __future__ import annotations

import math
from dataclasses import dataclass

from src.phase1.alias import canonicalize

@dataclass(frozen=True)
class GatingDecision:
    cs: float
    max_loops: int
    auto_gap: bool
    depth_boost: int  # Cs > 0.7이면 +1

def _clamp01(x: float) -> float:
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x

def compute_cs(question: str, idf_sum: float, *, cs_max_x: float = 20.0) -> float:
    """
    Cs = f(IDF합 + 문장 구조 복잡도) -> 0..1 정규화
    Phase1 W1-T2: 수치 고정 (cs_max_x=20.0)

    여기서 '문장 구조 복잡도'는 Phase1 범위에서 결정론적이고 단순해야 하므로:
    - 토큰 수 기반: tokens_count (최대 20 토큰까지 선형)
    - IDF 합: idf_sum (외부에서 주입; Phase1에서는 stats.log 기반으로 계산됨)
    """
    q = canonicalize(question)
    if not q:
        return 0.0

    tokens = q.split(" ")
    tok_n = len([t for t in tokens if t])
    # 구조 복잡도: 토큰 수(0..20)를 0..1로
    structure = min(tok_n, 20) / 20.0

    # IDF합 + 구조복잡도(0..1)를 같은 축으로 더한다.
    x = max(0.0, float(idf_sum)) + float(structure)

    # 0..1 정규화: x/cs_max_x (명세 고정 cs_max_x=20.0)
    return _clamp01(x / cs_max_x)

def decide(cs: float) -> GatingDecision:
    """
    구간 정책(명세 고정):
    - cs < 0.2: max_loops=0, auto_gap=False (cache miss면 즉시 UNKNOWN)
    - 0.2 <= cs <= 0.7: max_loops=4, auto_gap=True
    - cs > 0.7: max_loops=8, auto_gap=True, depth_boost=+1
    """
    cs = _clamp01(cs)

    if cs < 0.2:
        return GatingDecision(cs=cs, max_loops=0, auto_gap=False, depth_boost=0)
    if cs <= 0.7:
        return GatingDecision(cs=cs, max_loops=4, auto_gap=True, depth_boost=0)
    return GatingDecision(cs=cs, max_loops=8, auto_gap=True, depth_boost=1)
