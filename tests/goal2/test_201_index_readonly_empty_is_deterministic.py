from __future__ import annotations

import json
from pathlib import Path

from goal2.index.claim_index import build_claim_index_readonly


def _freeze(idx) -> str:
    as_dict = {k: {"slot": v.slot, "off": v.off} for k, v in idx.items()}
    return json.dumps(as_dict, sort_keys=True, separators=(",", ":"))


def test_index_readonly_empty_is_deterministic(tmp_path: Path) -> None:
    base = tmp_path

    a = build_claim_index_readonly(base)
    b = build_claim_index_readonly(base)

    assert _freeze(a) == _freeze(b)
    assert a == {}
