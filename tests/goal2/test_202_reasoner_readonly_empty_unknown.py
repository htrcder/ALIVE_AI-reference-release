from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly


def test_reasoner_readonly_empty_returns_unknown(tmp_path: Path) -> None:
    base = tmp_path
    r = answer_from_index_readonly(base, "hello")
    assert r.status_code == "UNKNOWN"
    assert r.cited_claim_ids == []
