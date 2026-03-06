from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly, MAX_LIMIT


def test_budget_clamp_negative_and_overflow(tmp_path: Path) -> None:
    base = tmp_path
    ssot_append_goal2(
        base,
        [{"id": "a", "confidence": 0.9}, {"id": "b", "confidence": 0.8}],
    )

    r_neg = answer_from_index_readonly(base, "q", limit=-10, threshold=0.0)
    assert r_neg.status_code == "OK"
    assert r_neg.cited_claim_ids == []  # limit -> 0

    r_big = answer_from_index_readonly(base, "q", limit=MAX_LIMIT + 999, threshold=0.0)
    assert r_big.status_code == "OK"
    assert len(r_big.cited_claim_ids) <= MAX_LIMIT
