from __future__ import annotations

from src.agent import ReasonerOutput, explain_v4_1
from src.runtime.llm_client import MockLLMClientV41



def _min_exportv5():
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_gate_e_tone_variance_truth_invariance() -> None:
    ev5 = _min_exportv5()
    rs = ReasonerOutput(status="OK", detail="verified")

    # LLM OFF
    off = explain_v4_1(ev5, rs, replay=False, use_llm=False, llm=None)

    # LLM ON (Mock)
    on = explain_v4_1(ev5, rs, replay=False, use_llm=True, llm=MockLLMClientV41())

    # Truth는 동일해야 한다 (Expression은 달라도 됨)
    assert off.truth.canonical_json() == on.truth.canonical_json()