from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple
import json
import unicodedata

from src.goal2.mathlock import get_mathlock, MathLockError


@dataclass(frozen=True)
class TieBreakSpec:
    order: List[str]


def load_tiebreak_spec() -> TieBreakSpec:
    ml = get_mathlock()
    order = ml["tiebreak_order"]
    if not isinstance(order, list) or not order:
        raise RuntimeError("MathLock tiebreak_order missing/empty")
    return TieBreakSpec(order=list(order))


def _canonical_json(item: Dict[str, Any]) -> str:
    # Spec §8: NFKC, no whitespace, stable JSON canonical string.
    s = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return unicodedata.normalize("NFKC", s)


def make_tiebreak_key_fn(primary_field: str = "primary_score") -> Callable[[Dict[str, Any]], Tuple]:
    """Deterministic tie-break key function bound to MathLock Spec V2 §8.

    Supported item fields:
      - primary score: by `primary_field` (default: 'primary_score')
      - independent_sources_plus: int
      - published_at: int|None (unix seconds; None oldest)
      - source_url: str
      - claim_key: str
      - any other fields are allowed; they participate only via canonical JSON fallback.

    Missing fields use deterministic defaults (0 / "" / None).
    """
    spec = load_tiebreak_spec()

    # Minimal sanity: ensure spec mentions required rules (avoid silent drift)
    joined = " | ".join(spec.order).lower()
    required_markers = ["primary", "independent", "published", "source_url", "claim_key", "json"]
    if not all(m in joined for m in required_markers):
        # Spec is present but not in expected form → ABORT (treat as MathLock breach)
        raise MathLockError("Tie-break spec markers missing; possible spec drift")

    def key(item: Dict[str, Any]) -> Tuple:
        primary = float(item.get(primary_field, 0.0))
        indep = int(item.get("independent_sources_plus", 0))

        published_at = item.get("published_at", None)
        if published_at is None:
            pub_key = 0  # oldest
        else:
            pub_key = -int(published_at)  # newer first

        source_url = str(item.get("source_url", ""))
        claim_key = str(item.get("claim_key", item.get("id", "")))

        canon = _canonical_json(item)

        # Order fixed by spec §8.
        return (
            -primary,
            -indep,
            pub_key,
            source_url,
            claim_key,
            canon,
        )

    return key
