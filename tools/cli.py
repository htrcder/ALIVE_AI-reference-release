from __future__ import annotations

# tools/cli.py 상단 import 근처에 추가
from src.goal2LLM.subjective_store import put_subjective_claim, get_subjective_hits
import sys
import argparse
from pathlib import Path
from typing import Any
import sys as _sys
import subprocess


from src.extract import extract
from src.runtime.llm_client import validate_exportv5, get_llm_client
from src.agent import explain, ReasonerOutput

# ✅ Phase8 실 Reasoner 엔트리(문자열 입력)
from src.phase8.real_reasoner import answer_with_phase4, RealReasonerConfig

REASONER_ENTRY = "src.phase8.real_reasoner.answer_with_phase4"


def _split_rules_path() -> Path:
    # repo 루트에서 실행된다는 전제(현재 너의 실행 방식과 동일)
    return Path("split_rules.log")


def _compact_meta(detail: str) -> str:
    # detail은 현재 "verified:<meta...>" 형태일 수도 있어서 방어적으로 처리
    d = (detail or "").strip()
    if d.startswith("verified:"):
        d = d[len("verified:") :]

    parts = d.split(";") if d else []
    keep = []
    for p2 in parts:
        if (
            p2.startswith("start=")
            or p2.startswith("target=")
            or p2.startswith("shard_s=")
            or p2.startswith("shard_t=")
            or p2.startswith("retries=")
            or p2.startswith("winners_only=")
        ):
            keep.append(p2)

    return ";".join(keep) if keep else "verified"



def _reasoner_str_to_output(s: str) -> ReasonerOutput:
    # Phase8 real_reasoner는 문자열을 반환한다: "OK:verified", "UNKNOWN", "UNKNOWN:detail"
    if s == "OK:verified" or s.startswith("OK:"):
        # "OK:verified" → status OK
        if s.startswith("OK:"):
            parts = s.split(":", 2)  # OK, verified, optional detail
            detail = parts[2] if len(parts) >= 3 else (parts[1] if len(parts) == 2 else "")
            return ReasonerOutput(status="OK", detail=detail)
        

    if s == "UNKNOWN":
        return ReasonerOutput(status="UNKNOWN", detail="NO_COORDS")

    if s.startswith("UNKNOWN:"):
        return ReasonerOutput(status="UNKNOWN", detail=s.split(":", 1)[1])

    # 예상 외 형식
    return ReasonerOutput(status="UNKNOWN", detail="BAD_REASONER_STRING")


def _run_reasoner(question: str, *, split_rules_log: Path) -> ReasonerOutput:
    try:
        cfg = RealReasonerConfig(split_rules_log=split_rules_log, knowledge_log=None)
        s = answer_with_phase4(question, cfg=cfg)
        return _reasoner_str_to_output(s)
    except Exception:
        return ReasonerOutput(status="UNKNOWN", detail="REASONER_EXCEPTION")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="alive-cli", add_help=True)
    p.add_argument("question", nargs="*", help="user question text")
    p.add_argument("--replay", action="store_true", help="replay mode: LLM call must be 0")
    p.add_argument("--compact", action="store_true", help="compact OK output (drop explain/p4)")
    p.add_argument("--use-llm", action="store_true", help="use Translator (non-replay only)")
    p.add_argument("--file", help="run questions from file (one per line)")
    p.add_argument("--out", default=".tmp/cli_report.tsv", help="report output path when using --file")
    p.add_argument("--split-rules", default=None, help="override split_rules.log path (default: repo root split_rules.log)")
    p.add_argument("--probe", action="store_true", help="print selected reasoner entry and exit")
    p.add_argument("--debug", action="store_true", help="print debug info to stderr")
    p.add_argument("--trace", action="store_true", help="print one-line deterministic trace to stderr")
    p.add_argument("--base", default=".tmp", help="base dir for SSOT (default: .tmp)")

    args = p.parse_args(argv)

    if args.file:
        # delegate to run_questions_file for deterministic report generation
        cmd = [
            sys.executable, "-m", "tools.run_questions_file",
            "--file", args.file,
            "--split-rules", args.split_rules,
            "--out", args.out,
        ]
        if args.replay:
            cmd.append("--replay")
        if args.use_llm:
            cmd.append("--use-llm")
        if args.compact:
            cmd.append("--compact")

        r = subprocess.run(cmd)
        return int(r.returncode)


    if args.probe:
        print(f"reasoner_entry={REASONER_ENTRY}")
        return 0

    q = " ".join(args.question).strip()
    if not q:
        print("UNKNOWN:EMPTY_QUESTION")
        return 2

    # Pipeline 고정: Extract → ExportV5 validate (Strict JSON)
    exportv5 = extract(q)
    validate_exportv5(exportv5)

    split_rules_log = Path(args.split_rules) if args.split_rules else _split_rules_path()
    reasoner = _run_reasoner(q, split_rules_log=split_rules_log)
    if args.trace:
        sys.stderr.write(f"[trace] status={reasoner.status} detail={reasoner.detail} q={q}\n")


    # ✅ compact 모드: explain() 대신 compact 메타를 바로 출력
    if args.compact and reasoner.status == "OK":
        meta = _compact_meta(reasoner.detail)
        ts = exportv5.get("meta", {}).get("timestamp", 0)
        print(f"OK(ts={ts}) {meta}")
        return 0


    if args.debug:
        _sys.stderr.write(f"[debug] reasoner_entry={REASONER_ENTRY}\n")
        _sys.stderr.write(f"[debug] reasoner_status={reasoner.status}\n")

    # tools/cli.py main() 안에서
    raw_tokens: list[str] = list(args.question or [])
    q = " ".join(raw_tokens).strip()
    if not q:
        print("UNKNOWN:EMPTY_QUESTION")
        return 2

    def _parse_kv_tokens(tokens: list[str]) -> dict[str, str]:
        out: dict[str, str] = {}
        for tok in tokens:
            if "=" not in tok:
                continue
            k, v = tok.split("=", 1)
            k = k.strip()
            v = v.strip()
            if k:
                out[k] = v
        return out

    # /remember
    if raw_tokens and raw_tokens[0] == "/remember":
        if args.replay:
            print("UNKNOWN:REPLAY_WRITE_FORBIDDEN")
            return 0
        kv = _parse_kv_tokens(raw_tokens[1:])
        topic = kv.get("topic", "").strip()
        statement = kv.get("statement", "").strip()
        if (not topic) or (not statement):
            print("UNKNOWN:BAD_REMEMBER_SYNTAX")
            return 2
        slot = put_subjective_claim(base=Path(args.base), topic=topic, statement=statement, input_ref="cli")
        print(f"OK: remembered slot={slot} [[MEM:{slot}]]")
        return 0

    # /mem
    if raw_tokens and raw_tokens[0] == "/mem":
        kv = _parse_kv_tokens(raw_tokens[1:])
        query = kv.get("q", "").strip()
        if not query:
            print("UNKNOWN:BAD_MEM_SYNTAX")
            return 2
        hits = get_subjective_hits(base=Path(args.base), query=query, limit=10)
        for h in hits:
            print(f"SUBJECTIVE: {h.statement} (topic={h.topic}) [[MEM:{h.slot_id}]]")
        print(f"OK: hits={len(hits)}")
        return 0

    llm = get_llm_client(replay=args.replay)
    text = explain(exportv5, reasoner, replay=args.replay, use_llm=args.use_llm, llm=llm)
    print(text)
    return 0

    



if __name__ == "__main__":
    raise SystemExit(main())
