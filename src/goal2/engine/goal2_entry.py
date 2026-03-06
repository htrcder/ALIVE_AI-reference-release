from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple, Optional

from src.goal2.claim_schema import ClaimPayload
from src.goal2.engine.types import EngineResult
from src.goal2.engine.minimal_engine import evaluate_claims_minimal

# 네 repo 현재 상태에 따라 mathlock_engine 모듈 경로가 다를 수 있어서,
# "있으면 쓰고, 없으면 fallback"으로 import를 가드한다(기본 OFF 훅이라 silent change 없음).
try:
    from src.goal2.engine.mathlock_engine import evaluate_claims_mathlock  # type: ignore
    from src.goal2.scoring import Evidence  # type: ignore
    HAS_MATHLOCK = True
except Exception:  # pragma: no cover
    Evidence = object  # type: ignore
    evaluate_claims_mathlock = None  # type: ignore
    HAS_MATHLOCK = False


@dataclass(frozen=True)
class Goal2EngineConfig:
    use_mathlock: bool = False  # default OFF (silent change 방지)


# EvidenceProvider는 "런타임-only"로만 쓰고 SSOT에 쓰기 금지
EvidenceProvider = Callable[[List[ClaimPayload], int], Dict[str, Tuple["Evidence", ...]]]


def null_evidence_provider(
    claims: List[ClaimPayload], as_of_unix: int
) -> Dict[str, Tuple["Evidence", ...]]:
    return {c["id"]: tuple() for c in claims}


def select_claim(
    claims: List[ClaimPayload],
    *,
    as_of_unix: int,
    cfg: Goal2EngineConfig,
    evidence_provider: EvidenceProvider = null_evidence_provider,
) -> EngineResult:
    if not claims:
        return EngineResult(status="UNKNOWN", selected_claim_id=None, confidence=0.0)

    # MathLock path is opt-in AND only if module exists
    if cfg.use_mathlock and HAS_MATHLOCK:
        ev_map = evidence_provider(claims, as_of_unix)
        has_any = any(len(ev_map.get(c["id"], tuple())) > 0 for c in claims)
        if has_any:
            return evaluate_claims_mathlock(claims, ev_map, as_of_unix=as_of_unix)

    # default: minimal (기존과 동일)
    return evaluate_claims_minimal(claims)
