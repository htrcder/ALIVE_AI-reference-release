from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_reasoner_from_index import answer_from_index_readonly
from goal2.engine.v4_ssot_bridge import ssot_append_goal2


def test_reasoner_sorts_by_score_when_no_id_match(tmp_path: Path) -> None:
    base = tmp_path

    # confidence가 score가 된다: high 먼저 나와야 함
    ssot_append_goal2(
        base,
        [
            {"id": "low", "confidence": 0.2},
            {"id": "high", "confidence": 0.9},
        ],
    )

    # 질문에 'low'/'high'가 포함되지 않게 해서 "score 정렬" 경로를 강제
    r = answer_from_index_readonly(base, "hello world", limit=2, threshold=0.0)


    assert r.status_code == "OK"
    assert r.cited_claim_ids == ["high", "low"]
