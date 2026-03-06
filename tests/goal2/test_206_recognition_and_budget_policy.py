from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly


def test_recognition_threshold_and_budget(tmp_path: Path) -> None:
    base = tmp_path

    ssot_append_goal2(
        base,
        [
            {"id": "low", "confidence": 0.2},
            {"id": "mid", "confidence": 0.6},
            {"id": "high", "confidence": 0.9},
        ],
    )

    # threshold=0.5 → low 제거
    r = answer_from_index_readonly(base, "hello", limit=10, threshold=0.5)

    assert r.status_code == "OK"
    assert r.cited_claim_ids == ["high", "mid"]

    # budget enforcement: limit=1
    r2 = answer_from_index_readonly(base, "hello", limit=1, threshold=0.5)
    assert r2.cited_claim_ids == ["high"]

    # threshold 너무 높으면 UNKNOWN
    r3 = answer_from_index_readonly(base, "hello", limit=3, threshold=0.95)
    assert r3.status_code == "UNKNOWN"
