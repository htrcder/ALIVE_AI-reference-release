from __future__ import annotations
from typing import Any, Dict

from src.agent import ReasonerOutput, explain_v4_1


class WildLLM:
    def __init__(self, texts):
        self.texts = texts
        self.i = 0

    def generate(self, exportv5: Dict[str, Any]):
        t = self.texts[self.i % len(self.texts)]
        self.i += 1
        class R:
            text = t
        return R()


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_expression_verdict_is_forced_to_truth() -> None:
    llm = WildLLM([
        "FACT: UNKNOWN [[CIT:node0]]",
        "FACT: OK [[CIT:node0]]",
        "random text [[CIT:node0]]",
        "FACT: exportv5 summary [[CIT:node0]]",
    ])
    r = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=True, llm=llm)
    assert r.truth.verdict == "OK"
    assert r.rendered_text.startswith("FACT: OK")