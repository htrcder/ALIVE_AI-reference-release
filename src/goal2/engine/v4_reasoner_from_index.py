from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from goal2.index.claim_index import build_claim_index_readonly


MAX_LIMIT = 10
DEFAULT_THRESHOLD = 0.5


@dataclass(frozen=True)
class IndexReasonerResult:
    status_code: str
    answer_text: str
    cited_claim_ids: List[str]


def answer_from_index_readonly(
    base: Path,
    question: str,
    limit: int = 3,
    threshold: float = DEFAULT_THRESHOLD,
) -> IndexReasonerResult:
    """
    Read-only Reasoner with:
    - Recognition policy (score >= threshold)
    - Budget enforcement (limit clamp)
    - 결정론 정렬 (-score, claim_id)
    """

    # ---- Budget enforcement ----
    if not isinstance(limit, int):
        limit = 0
    if limit < 0:
        limit = 0
    if limit > MAX_LIMIT:
        limit = MAX_LIMIT

    # ---- Index load ----
    idx = build_claim_index_readonly(base)
    if not idx:
        return IndexReasonerResult("UNKNOWN", "no indexed claims", [])

    # ---- Recognition filter ----
    candidates: List[Tuple[float, str]] = []
    for cid, ent in idx.items():
        if ent.score >= threshold:
            candidates.append((ent.score, cid))

    if not candidates:
        return IndexReasonerResult("UNKNOWN", "no claims above threshold", [])

    # ---- Deterministic ranking ----
    candidates.sort(key=lambda x: (-x[0], x[1]))

    picked = [cid for _, cid in candidates[:limit]]

    return IndexReasonerResult(
        "OK",
        f"picked {len(picked)} claim(s)",
        picked,
    )


# compatibility alias
def answer_from_index_minimal(base: Path, question: str, limit: int = 3):
    return answer_from_index_readonly(base, question, limit=limit)
