from __future__ import annotations

import argparse
import sys

from dataclasses import dataclass
from pathlib import Path

from src.extract import extract
from src.runtime.llm_client import validate_exportv5, get_llm_client
from src.agent import explain, ReasonerOutput
from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import answer_with_phase4, RealReasonerConfig, parse_two_coords


@dataclass(frozen=True)
class Row:
    idx: int
    question: str
    status: str
    detail: str
    cause: str


def _reasoner_str_to_output(s: str) -> ReasonerOutput:
    
    if s is None:
        # deterministic: treat missing output as UNKNOWN
        return ReasonerOutput(status="UNKNOWN", detail="")
    
    # OK formats:
    # - OK:verified
    # - OK:verified:<detail>
    if s.startswith("OK:"):
        parts = s.split(":", 2)  # OK, verified, optional detail
        detail = parts[2] if len(parts) >= 3 else (parts[1] if len(parts) == 2 else "")
        return ReasonerOutput(status="OK", detail=detail)

    if s == "UNKNOWN":
        return ReasonerOutput(status="UNKNOWN", detail="NO_COORDS")

    if s.startswith("UNKNOWN:"):
        return ReasonerOutput(status="UNKNOWN", detail=s.split(":", 1)[1])

    return ReasonerOutput(status="UNKNOWN", detail="BAD_REASONER_STRING")



def _classify_unknown(question: str, *, split_rules_log: Path) -> str:
    coords = parse_two_coords(question)
    if coords is None:
        return "NO_COORDS"

    (sx, sy), (tx, ty) = coords
    idx = SplitRulesLog(split_rules_log).replay()
    ss = idx.get_shard(sx, sy)
    ts = idx.get_shard(tx, ty)

    if ss == 0 and ts == 0:
        return "NO_ROUTE_BOTH"
    if ss == 0:
        return "NO_ROUTE_START"
    if ts == 0:
        return "NO_ROUTE_TARGET"
    if ss != ts:
        return "DIFFERENT_SHARD"
    return "SAME_SHARD_BUT_DISCONNECTED"


def _unknown_meta(question: str, *, split_rules_log: Path) -> tuple[str, str]:
    """
    Returns (cause, meta_detail) deterministically for UNKNOWN cases.
    meta_detail is appended/used only by tools.run_questions_file.
    """
    coords = parse_two_coords(question)
    if coords is None:
        return "NO_COORDS", "NO_COORDS"

    (sx, sy), (tx, ty) = coords
    idx = SplitRulesLog(split_rules_log).replay()
    ss = idx.get_shard(sx, sy)
    ts = idx.get_shard(tx, ty)

    # meta string kept stable: same key order always
    meta = f"start=({sx},{sy});target=({tx},{ty});shard_s={ss};shard_t={ts}"

    if ss == 0 and ts == 0:
        return "NO_ROUTE_BOTH", meta
    if ss == 0:
        return "NO_ROUTE_START", meta
    if ts == 0:
        return "NO_ROUTE_TARGET", meta
    if ss != ts:
        return "DIFFERENT_SHARD", meta
    return "SAME_SHARD_BUT_DISCONNECTED", meta



def run_one(question: str, *, replay: bool, use_llm: bool, split_rules_log: Path) -> tuple[str, str, str]:
    q = question.strip()
    if not q:
        return "UNKNOWN", "EMPTY_QUESTION", "EMPTY_QUESTION"

    exportv5 = extract(q)
    validate_exportv5(exportv5)

    cfg = RealReasonerConfig(split_rules_log=split_rules_log)
    s = answer_with_phase4(q, cfg=cfg)
    r = _reasoner_str_to_output(s)

    if r.status == "OK":
        cause = "OK"
    else:
        cause, meta = _unknown_meta(q, split_rules_log=split_rules_log)

        # Enrich reason_detail deterministically when empty or too generic.
        # Keep existing detail if it already contains something specific.
        if r.detail in ("", "BAD_REASONER_STRING") and meta:
            r = ReasonerOutput(status="UNKNOWN", detail=meta)
        elif r.detail == "NO_COORDS":
            # keep as-is
            pass
        elif meta and meta not in r.detail:
            # append meta for visibility without losing existing detail
            r = ReasonerOutput(status="UNKNOWN", detail=f"{r.detail};{meta}")


    llm = get_llm_client(replay=replay)
    text = explain(exportv5, r, replay=replay, use_llm=use_llm, llm=llm)

    return r.status, r.detail, cause


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="run-questions-file")
    p.add_argument("--compact", action="store_true", help="compact reason_detail (drop explain/p4)")
    p.add_argument("--file", required=True, help="questions file (one per line)")
    p.add_argument("--split-rules", default="split_rules.log", help="split_rules.log path")
    p.add_argument("--replay", action="store_true", help="replay mode (LLM 0-call)")
    p.add_argument("--use-llm", action="store_true", help="non-replay translator on")
    p.add_argument("--out", default=".tmp/questions_report.tsv", help="report output tsv path")
    args = p.parse_args(argv)

    split_rules_log = Path(args.split_rules)
    qfile = Path(args.file)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    rows: list[Row] = []
    lines = qfile.read_text(encoding="utf-8", errors="ignore").splitlines()

    for i, line in enumerate(lines, 1):
        status, detail, cause = run_one(
            line,
            replay=args.replay,
            use_llm=args.use_llm,
            split_rules_log=split_rules_log,
        )
        rows.append(Row(i, line, status, detail, cause))

    # TSV 저장
    with out.open("w", encoding="utf-8", newline="\n") as f:
        f.write("idx\tstatus\tcause\treason_detail\tquestion\n")
        for r in rows:
            detail = r.detail

            if args.compact and r.status == "OK":
                # keep only start/target/shards + retries/winners_only
                # drop explain and p4 for readability
                parts = detail.split(";")
                keep = []
                for p2 in parts:
                    if p2.startswith("start=") or p2.startswith("target=") or p2.startswith("shard_s=") or p2.startswith("shard_t=") or p2.startswith("retries=") or p2.startswith("winners_only="):
                        keep.append(p2)
                detail = ";".join(keep) if keep else "verified"

            f.write(f"{r.idx}\t{r.status}\t{r.cause}\t{detail}\t{r.question}\n")


    # 요약 출력
    counts: dict[str, int] = {}
    for r in rows:
        counts[r.cause] = counts.get(r.cause, 0) + 1

    print(f"OK wrote {out}")
    for k in sorted(counts.keys()):
        print(f"{k}\t{counts[k]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
