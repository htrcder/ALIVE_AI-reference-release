from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4
from src.phase8.reasoner_adapter import ReasonerAdapter
from src.phase8.translator import StrictTranslator, make_min_exportv5
from src.runtime.kernel_runner import KernelRunner
from src.phase7.kernel import Kernel
from src.runtime.llm_client import MockLLMClient, AbortError


def _fail(msg: str) -> None:
    print(f"[FAIL] {msg}")
    raise SystemExit(1)


def _ok(msg: str) -> None:
    print(f"[OK] {msg}")


def gate_strict_json_abort() -> None:
    llm = MockLLMClient()

    ok_payload = make_min_exportv5()
    llm.generate(ok_payload)
    _ok("strict-json: minimal exportv5 accepted")

    bad = make_min_exportv5()
    bad["meta"]["question"] = "NO"  # banned key

    try:
        llm.generate(bad)
        _fail("strict-json: banned key did NOT abort")
    except AbortError:
        _ok("strict-json: banned key abort works")


def gate_kernel_translator_path() -> None:
    adapter = ReasonerAdapter(translator=StrictTranslator())
    k = Kernel(reasoner_adapter=adapter)
    runner = KernelRunner(k)

    res = runner.ask("hello", timeout_ms=500)
    if res.status != "OK":
        _fail("kernel+translator: timeout or not OK")
    if res.answer != "LLM_OK:ts=0":
        _fail(f"kernel+translator: unexpected answer: {res.answer}")

    _ok("kernel+translator: OK")


def gate_real_reasoner_unknown_for_missing_coords() -> None:
    with tempfile.TemporaryDirectory() as td:
        log = Path(td) / "split_rules.log"
        s = SplitRulesLog(log)
        # SSOT append-only 기록(최소 1개는 넣어둠)
        s.append_split(1, 1, 1)

        cfg = RealReasonerConfig(split_rules_log=log)

        def real(q: str) -> str:
            return answer_with_phase4(q, cfg=cfg)

        adapter = ReasonerAdapter(reasoner_fn=real)
        k = Kernel(reasoner_adapter=adapter)
        runner = KernelRunner(k)

        res = runner.ask("no coords here", timeout_ms=500)
        if res.status != "OK":
            _fail("real-reasoner: timeout or not OK")
        if res.answer != "UNKNOWN":
            _fail(f"real-reasoner: expected UNKNOWN, got: {res.answer}")

        _ok("real-reasoner: missing coords -> UNKNOWN")


def main() -> None:
    gate_strict_json_abort()
    gate_kernel_translator_path()
    gate_real_reasoner_unknown_for_missing_coords()
    print("[PASS] phase8_gate")


if __name__ == "__main__":
    main()
