from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any

from src.goal2.claim_schema import ClaimPayload
from src.goal2.engine.types import EngineResult
from src.goal2.scoring import Evidence, aggregate_scores, time_decay, source_weight
from src.goal2.tiebreak import make_tiebreak_key_fn


@dataclass(frozen=True)
class ClaimMetrics:
    claim_id: str
    claim_key: str
    s_net: float
    confidence: float
    verdict: str
    independent_sources_plus: int
    published_at: Optional[int]
    source_url: str
    recency: float
    source_weight_max: float


def _metrics_from_evidence(
    claim: ClaimPayload,
    evidences: Tuple[Evidence, ...],
    as_of_unix: int,
) -> ClaimMetrics:
    agg = aggregate_scores(evidences, as_of_unix=as_of_unix)

    newest_pub: Optional[int] = None
    src_url = ""
    max_sw = 0.0
    indep_plus_ids = set()

    for e in evidences:
        sw = source_weight(e.source_tier, e.evidence_type)
        if sw > max_sw:
            max_sw = sw

        if e.supports == 1:
            indep_plus_ids.add(e.source_id)

            if e.published_at is not None:
                p = int(e.published_at)
                if newest_pub is None or p > newest_pub:
                    newest_pub = p

            if src_url == "" or e.source_url < src_url:
                src_url = e.source_url

    rec = time_decay(as_of_unix, newest_pub)

    return ClaimMetrics(
        claim_id=claim["id"],
        claim_key=claim["id"],
        s_net=float(agg["S_net"]),
        confidence=float(agg["confidence"]),
        verdict=str(agg["verdict"]),
        independent_sources_plus=len(indep_plus_ids),
        published_at=newest_pub,
        source_url=src_url,
        recency=rec,
        source_weight_max=max_sw,
    )


def evaluate_claims_mathlock(
    claims: List[ClaimPayload],
    evidences_by_claim_id: Dict[str, Tuple[Evidence, ...]],
    as_of_unix: int,
) -> EngineResult:
    if not claims:
        return EngineResult(status="UNKNOWN", selected_claim_id=None, confidence=0.0)

    metrics: List[ClaimMetrics] = []
    for c in claims:
        evs = evidences_by_claim_id.get(c["id"], tuple())
        if not isinstance(evs, tuple):
            raise TypeError("evidences_by_claim_id values must be tuple[Evidence,...]")
        metrics.append(_metrics_from_evidence(c, evs, as_of_unix=as_of_unix))

    key_fn = make_tiebreak_key_fn(primary_field="primary_score")

    candidates: List[Dict[str, Any]] = []
    for m in metrics:
        candidates.append(
            {
                "primary_score": m.s_net,
                "independent_sources_plus": m.independent_sources_plus,
                "published_at": m.published_at,
                "source_url": m.source_url,
                "claim_key": m.claim_key,
                "confidence": m.confidence,
                "verdict": m.verdict,
                "id": m.claim_id,
            }
        )

    ranked = sorted(candidates, key=key_fn)
    best = ranked[0]

    verdict = str(best["verdict"])
    conf = float(best["confidence"])

    if verdict == "DISPUTED":
        return EngineResult(status="CONFLICT", selected_claim_id=None, confidence=conf)

    if verdict in ("VERIFIED", "PROVISIONAL"):
        return EngineResult(status="OK", selected_claim_id=str(best["id"]), confidence=conf)

    return EngineResult(status="UNKNOWN", selected_claim_id=None, confidence=conf)
