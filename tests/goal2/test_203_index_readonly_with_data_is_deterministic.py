from __future__ import annotations

import json
from pathlib import Path

from goal2.index.claim_index import build_claim_index_readonly
from goal2.engine.v4_ssot_bridge import ssot_append_goal2


def _freeze(idx) -> str:
    as_dict = {k: {"slot": v.slot, "off": v.off} for k, v in idx.items()}
    return json.dumps(as_dict, sort_keys=True, separators=(",", ":"))


def test_index_readonly_with_data_is_deterministic(tmp_path: Path) -> None:
    base = tmp_path
    ssot_append_goal2(base, [{"id": "x1", "confidence": 0.9}])

    a = build_claim_index_readonly(base)
    b = build_claim_index_readonly(base)

    assert _freeze(a) == _freeze(b)
    assert list(a.keys()) == ["x1"]
