from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly


def test_threshold_boundary_is_inclusive(tmp_path: Path) -> None:
    base = tmp_path
    ssot_append_goal2(base, [{"id": "edge", "confidence": 0.5}])

    r = answer_from_index_readonly(base, "q", limit=3, threshold=0.5)
    assert r.status_code == "OK"
    assert r.cited_claim_ids == ["edge"]
