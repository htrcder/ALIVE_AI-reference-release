from __future__ import annotations

"""CLI 실사용 시나리오 점검 도구.

목적:
- "현재 레포 상태"(split_rules.log / SSOT 기준)에서 CLI가 어떤 UNKNOWN을 내는지
  5~10개 고정 시나리오로 빠르게 점검한다.

주의:
- 이 도구는 SSOT를 변경하지 않는다.
- 출력은 표준 출력만 사용한다.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path

from src.extract import extract
from src.runtime.llm_client import validate_exportv5, get_llm_client
from src.agent import explain, ReasonerOutput
from src.phase8.real_reasoner import answer_with_phase4, RealReasonerConfig


@dataclass(frozen=True)
class Scenario:
    name: str
    question: str


def _reasoner_str_to_output(s: str) -> ReasonerOutput:
    if s == "OK:verified" or s.startswith("OK:"):
        detail = s.split(":", 1)[1] if ":" in s else ""
        return ReasonerOutput(status="OK", detail=detail)
    if s == "UNKNOWN":
        return ReasonerOutput(status="UNKNOWN", detail="NO_COORDS")
    if s.startswith("UNKNOWN:"):
        return ReasonerOutput(status="UNKNOWN", detail=s.split(":", 1)[1])
    return ReasonerOutput(status="UNKNOWN", detail="BAD_REASONER_STRING")


def run_once(question: str, *, replay: bool, use_llm: bool, split_rules_log: Path) -> str:
    exportv5 = extract(question)
    validate_exportv5(exportv5)

    cfg = RealReasonerConfig(split_rules_log=split_rules_log)
    s = answer_with_phase4(question, cfg=cfg)
    reasoner = _reasoner_str_to_output(s)

    llm = get_llm_client(replay=replay)
    return explain(exportv5, reasoner, replay=replay, use_llm=use_llm, llm=llm)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cli-scenarios", add_help=True)
    p.add_argument("--replay", action="store_true", help="replay mode (LLM 0-call)")
    p.add_argument("--use-llm", action="store_true", help="non-replay에서만 translator 사용")
    p.add_argument("--split-rules", default="split_rules.log", help="split_rules.log path")
    args = p.parse_args(argv)

    split_rules_log = Path(args.split_rules)

    scenarios = [
        Scenario("S1_empty", ""),
        Scenario("S2_no_coords", "hello"),
        Scenario("S3_same_node_paren", "check (1,1) -> (1,1)"),
        Scenario("S4_same_node_bracket", "check [1,1] -> [1,1]"),
        Scenario("S5_two_pairs_plain", "1,1 -> 1,1"),
        Scenario("S6_disconnected_default", "path? (1,1) -> (2,2)"),
        Scenario("S7_disconnected_bracket", "path? [1,1] -> [2,2]"),
        Scenario("S8_disconnected_plain", "1,1 to 2,2"),
    ]

    print("name\tquestion\toutput")
    for sc in scenarios:
        q = sc.question
        if not q:
            out = "UNKNOWN:EMPTY_QUESTION"
        else:
            out = run_once(q, replay=args.replay, use_llm=args.use_llm, split_rules_log=split_rules_log)
        print(f"{sc.name}\t{q}\t{out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
