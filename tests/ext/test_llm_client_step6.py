from __future__ import annotations

import os
from typing import Any, Dict

from src.runtime.llm_client import RealLLMClient, get_llm_client


def _min_exportv5() -> Dict[str, Any]:
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_step6_replay_forces_mock_even_if_env_on(monkeypatch) -> None:
    monkeypatch.setenv("ALIVE_LLM", "1")
    monkeypatch.setenv("ALIVE_LLM_ENDPOINT", "http://example.invalid")  # 있어도 replay면 무시

    c = get_llm_client(replay=True)
    assert c.__class__.__name__ == "MockLLMClient"


def test_step6_real_llm_opt_in_and_monkeypatch_no_network(monkeypatch) -> None:
    monkeypatch.setenv("ALIVE_LLM", "1")
    monkeypatch.setenv("ALIVE_LLM_ENDPOINT", "http://example.invalid")

    # 실 클라이언트가 선택되는지 확인
    c = get_llm_client(replay=False)
    assert c.__class__.__name__ == "RealLLMClient"

    # 네트워크 호출은 금지 → _call_endpoint를 monkeypatch로 대체
    def fake_call(self: RealLLMClient, exportv5: Dict[str, Any]) -> str:
        return "REAL_OK"

    monkeypatch.setattr(RealLLMClient, "_call_endpoint", fake_call, raising=True)

    out = c.generate(_min_exportv5())
    assert out.text == "REAL_OK"


def test_step6_real_llm_failure_returns_unknown(monkeypatch) -> None:
    # 직접 RealLLMClient를 만들어서 실패 폴백(UNKNOWN) 확인
    c = RealLLMClient(endpoint="http://example.invalid", timeout_s=0.001)

    def boom(self: RealLLMClient, exportv5: Dict[str, Any]) -> str:
        raise TimeoutError("no network in tests")

    monkeypatch.setattr(RealLLMClient, "_call_endpoint", boom, raising=True)

    out = c.generate(_min_exportv5())
    assert out.text == "UNKNOWN"
