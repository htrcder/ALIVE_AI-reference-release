from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

import pytest

from src.agent import ExplanationLayer, ExplainConfig, ReasonerOutput
from src.runtime.llm_client import AbortError


@dataclass(frozen=True)
class _LLMOut:
    status: str
    text: str


class CountingLLM:
    def __init__(self) -> None:
        self.calls = 0

    def generate(self, exportv5: Dict[str, Any]) -> _LLMOut:
        self.calls += 1
        # ExportV5 검증은 ExplanationLayer에서 수행한다.
        return _LLMOut(status="OK", text="LLM_TEXT")


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_step5_replay_mode_calls_llm_zero() -> None:
    llm = CountingLLM()
    layer = ExplanationLayer(llm=llm, cfg=ExplainConfig(replay=True, use_llm=True))

    out = layer.explain(exportv5=_min_exportv5(), reasoner=ReasonerOutput(status="OK", detail=""))
    assert llm.calls == 0
    assert out.startswith("OK(")


def test_step5_non_replay_use_llm_calls_once() -> None:
    llm = CountingLLM()
    layer = ExplanationLayer(llm=llm, cfg=ExplainConfig(replay=False, use_llm=True))

    out = layer.explain(exportv5=_min_exportv5(), reasoner=ReasonerOutput(status="OK", detail=""))
    assert llm.calls == 1
    assert out == "LLM_TEXT"


def test_step5_banned_key_abort() -> None:
    llm = CountingLLM()
    layer = ExplanationLayer(llm=llm, cfg=ExplainConfig(replay=False, use_llm=True))

    bad = {"meta": {"version": 5, "question": "NO"}, "nodes": [], "edges": []}
    with pytest.raises(AbortError):
        layer.explain(exportv5=bad, reasoner=ReasonerOutput(status="OK", detail=""))
    assert llm.calls == 0
