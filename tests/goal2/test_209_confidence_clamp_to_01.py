from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.index.claim_index import build_claim_index_readonly


def test_confidence_clamps_to_01(tmp_path: Path) -> None:
    base = tmp_path

    ssot_append_goal2(
        base,
        [
            {"id": "too_high", "confidence": 1.5},
            {"id": "too_low", "confidence": -0.3},
            {"id": "ok", "confidence": 0.4},
        ],
    )

    idx = build_claim_index_readonly(base)

    assert idx["too_high"].score == 1.0
    assert idx["too_low"].score == 0.0
    assert idx["ok"].score == 0.4
