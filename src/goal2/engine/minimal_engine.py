from __future__ import annotations
from typing import List, Dict, Any

from src.goal2.claim_schema import ClaimPayload
from src.goal2.engine.types import EngineResult
from src.goal2.tiebreak import make_tiebreak_key_fn


def _candidate_view(claim: ClaimPayload) -> Dict[str, Any]:
    # Minimal deterministic candidate view.
    # NOTE: Goal2 MathLock full scoring needs Evidence objects (L1 fetch metadata).
    # Here we only surface fields available in ClaimPayload without guessing.
    observed_bucket = int(claim["time"]["observed_bucket"])
    event_time = claim["time"]["event_time"]
    return {
        "id": claim["id"],
        # Spec §8 fields (when present); we fill what we can deterministically.
        "primary_score": 0.0,
        "independent_sources_plus": 0,
        "published_at": int(event_time) if event_time is not None else None,
        "source_url": "",
        "claim_key": claim["id"],
        # Legacy / debug fields
        "confidence": 0.0,
        "recency": observed_bucket,
        "source_weight": 0.0,
    }


def evaluate_claims_minimal(claims: List[ClaimPayload]) -> EngineResult:
    """
    Minimal engine v3:
    - 0 claims -> UNKNOWN
    - 1 claim  -> OK (confidence=1.0)
    - multiple -> pick ONE deterministically using MathLock tie-breakers (§8)
      (using only fields available in ClaimPayload; no guessing)
    """
    if len(claims) == 0:
        return EngineResult(status="UNKNOWN", selected_claim_id=None, confidence=0.0)

    if len(claims) == 1:
        return EngineResult(status="OK", selected_claim_id=claims[0]["id"], confidence=1.0)

    key_fn = make_tiebreak_key_fn(primary_field="primary_score")
    ranked = sorted((_candidate_view(c) for c in claims), key=key_fn)
    picked = ranked[0]["id"]
    return EngineResult(status="OK", selected_claim_id=picked, confidence=0.0)
