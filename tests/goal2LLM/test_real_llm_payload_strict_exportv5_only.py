from __future__ import annotations

import json
from typing import Any, Dict

from src.runtime.llm_client import validate_exportv5


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_exportv5_is_self_contained_json() -> None:
    ev5 = _min_exportv5()
    validate_exportv5(ev5)
    s = json.dumps(ev5, ensure_ascii=False)
    obj = json.loads(s)
    assert obj["meta"]["timestamp"] == 0
    assert "nodes" in obj and "edges" in obj