from __future__ import annotations

import os
import pytest

from src.agent import ReasonerOutput, explain_v4_1
from src.runtime.real_llm_client import RealLLMClient, RealLLMConfig


def _min_exportv5():
    return {"meta": {"timestamp": 7, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []


}
@pytest.mark.skipif(os.environ.get("ALIVE_LLM_E2E", "") != "1", reason="set ALIVE_LLM_E2E=1 to run online smoke test")
def test_real_llm_online_smoke() -> None:
    llm = RealLLMClient(RealLLMConfig(endpoint="http://127.0.0.1:8001/llm", timeout_sec=2.0))
    r = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=True, llm=llm)
    assert r.truth.verdict in ("OK", "UNKNOWN")
    assert "[[CIT:" in r.rendered_text