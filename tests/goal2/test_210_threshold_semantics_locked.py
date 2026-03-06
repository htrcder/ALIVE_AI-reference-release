from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly


def test_threshold_semantics_locked(tmp_path: Path) -> None:
    base = tmp_path

    ssot_append_goal2(
        base,
        [
            {"id": "c0", "confidence": 0.0},
            {"id": "c1", "confidence": 1.0},
        ],
    )

    # threshold=0.0 -> 둘 다 통과(정렬은 score desc)
    r0 = answer_from_index_readonly(base, "q", limit=10, threshold=0.0)
    assert r0.status_code == "OK"
    assert r0.cited_claim_ids == ["c1", "c0"]

    # threshold=1.0 -> 1.0만 통과
    r1 = answer_from_index_readonly(base, "q", limit=10, threshold=1.0)
    assert r1.status_code == "OK"
    assert r1.cited_claim_ids == ["c1"]

    # threshold>1.0 -> 아무도 통과 못해서 UNKNOWN
    r2 = answer_from_index_readonly(base, "q", limit=10, threshold=1.0001)
    assert r2.status_code == "UNKNOWN"
    assert r2.cited_claim_ids == []
