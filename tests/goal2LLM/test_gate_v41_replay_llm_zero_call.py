from __future__ import annotations

from typing import Any, Dict

from src.agent import ReasonerOutput, explain_v4_1


class CountLLM:
    def __init__(self) -> None:
        self.calls = 0

    def generate(self, exportv5: Dict[str, Any]):
        self.calls += 1
        class R:
            text = "FACT: LLM [[CIT:node0]]"
        return R()


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_gate_c_replay_llm_zero_call() -> None:
    llm = CountLLM()
    r = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=True, use_llm=True, llm=llm)
    assert llm.calls == 0
    # replay 경로에서 Truth는 결정론이어야 함
    assert r.truth.verdict in ("OK", "UNKNOWN")