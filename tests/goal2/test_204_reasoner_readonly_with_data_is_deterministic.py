from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly


def test_reasoner_readonly_with_data_is_deterministic(tmp_path: Path) -> None:
    base = tmp_path
    ssot_append_goal2(base, [{"id": "x1", "confidence": 0.9}])

    r1 = answer_from_index_readonly(base, "hello", limit=3)
    r2 = answer_from_index_readonly(base, "hello", limit=3)

    assert r1 == r2
    assert r1.status_code == "OK"
    assert r1.cited_claim_ids == ["x1"]
