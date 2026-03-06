from __future__ import annotations

import json
from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal2.index.claim_index import build_claim_index


def _freeze(index) -> str:
    # ClaimIndexEntry를 json으로 고정(결정론 비교)
    as_dict = {
        k: {"claim_id": v.claim_id, "slot": v.slot, "off": v.off}
        for k, v in index.items()
    }
    return json.dumps(as_dict, sort_keys=True, separators=(",", ":"))


def test_index_build_is_deterministic(tmp_path: Path) -> None:
    base = tmp_path
    claims = [
        {"id": "c1", "text": "alpha", "confidence": 0.7, "recheck_days": 30},
        {"id": "c2", "text": "beta", "confidence": 0.7, "recheck_days": 30},
    ]
    ssot_append_goal2(base, claims)

    a = build_claim_index(base)
    b = build_claim_index(base)

    assert _freeze(a) == _freeze(b)
