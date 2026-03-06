from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_minimal


def test_reasoner_unknown_when_empty(tmp_path: Path) -> None:
    base = tmp_path
    r = answer_from_index_minimal(base, "anything")
    assert r.status_code == "UNKNOWN"
    assert r.cited_claim_ids == []


def test_reasoner_ok_when_index_has_claims(tmp_path: Path) -> None:
    base = tmp_path
    claims = [
        {"id": "cAAA", "text": "alpha", "confidence": 0.7, "recheck_days": 30},
        {"id": "cBBB", "text": "beta", "confidence": 0.7, "recheck_days": 30},
    ]
    ssot_append_goal2(base, claims)

    r = answer_from_index_minimal(base, "question")
    assert r.status_code == "OK"
    assert len(r.cited_claim_ids) >= 1
