# src/goal2/engine/router.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Protocol, Tuple

from src.goal2.claim_schema import ClaimPayload
from src.goal2.engine.types import EngineResult
from src.goal2.engine.minimal_engine import evaluate_claims_minimal
from src.goal2.engine.mathlock_engine import evaluate_claims_mathlock
from src.goal2.scoring import Evidence


class EvidenceProvider(Protocol):
    def build(
        self, claims: List[ClaimPayload], *, as_of_unix: int
    ) -> Dict[str, Tuple[Evidence, ...]]:
        """
        MUST be deterministic given same inputs.
        MUST NOT write to SSOT (runtime only).
        """


@dataclass(frozen=True)
class NullEvidenceProvider:
    def build(
        self, claims: List[ClaimPayload], *, as_of_unix: int
    ) -> Dict[str, Tuple[Evidence, ...]]:
        return {c["id"]: tuple() for c in claims}


def evaluate_claims_router(
    claims: List[ClaimPayload],
    *,
    as_of_unix: int,
    evidence_provider: EvidenceProvider,
) -> EngineResult:
    """
    Deterministic router:
      - if ANY claim has evidence -> mathlock_engine
      - else -> minimal_engine (exact prior behavior)
    """
    ev_map = evidence_provider.build(claims, as_of_unix=as_of_unix)
    has_any = any(len(ev_map.get(c["id"], tuple())) > 0 for c in claims)

    if has_any:
        return evaluate_claims_mathlock(claims, ev_map, as_of_unix=as_of_unix)

    return evaluate_claims_minimal(claims)
