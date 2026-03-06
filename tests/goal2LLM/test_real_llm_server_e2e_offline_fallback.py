from __future__ import annotations

from src.agent import ReasonerOutput, explain_v4_1
from src.runtime.real_llm_client import RealLLMClient, RealLLMConfig


def _min_exportv5():
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_real_llm_offline_fallback() -> None:
    # 포트가 안 열려있을 확률이 높은 포트로 intentionally fail
    llm = RealLLMClient(RealLLMConfig(endpoint="http://127.0.0.1:59999/llm", timeout_sec=0.2))
    r = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=True, llm=llm)
    assert r.truth.verdict == "OK"
    assert "[[CIT:" in r.rendered_text