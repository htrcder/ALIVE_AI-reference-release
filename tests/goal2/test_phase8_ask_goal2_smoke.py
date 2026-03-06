import os

from src.phase7.kernel import Kernel
from src.phase8.reasoner_adapter import ReasonerAdapter
from src.phase8.translator import StrictTranslator
from src.runtime.kernel_runner import KernelRunner
from src.goal2.engine.goal2_entry import Goal2EngineConfig


def test_phase8_ask_goal2_smoke_env_on(monkeypatch):
    # 옵션 ON
    monkeypatch.setenv("ALIVE_GOAL2_SELECT", "1")
    monkeypatch.setenv("ALIVE_GOAL2_ASOF", "0")

    # Goal2는 기본 minimal로 선택(증거 없음)
    adapter = ReasonerAdapter(translator=StrictTranslator(), goal2_cfg=Goal2EngineConfig(use_mathlock=False))
    k = Kernel(reasoner_adapter=adapter)
    runner = KernelRunner(k)

    res = runner.ask("hello world", timeout_ms=500)
    assert res.status == "OK"
    assert res.answer.startswith("OK:selected:")
