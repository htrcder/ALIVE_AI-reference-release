from __future__ import annotations

from typing import Any, Dict

from src.agent import ReasonerOutput, explain_v4_1


class FailingLLM:
    def generate(self, exportv5: Dict[str, Any]):
        raise RuntimeError("REAL_LLM_REQUEST_FAILED:TimeoutError")


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_real_llm_failure_fallback_is_deterministic_and_has_cit() -> None:
    r = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=True, llm=FailingLLM())
    assert r.truth.verdict == "OK"
    assert "[[CIT:" in r.rendered_text