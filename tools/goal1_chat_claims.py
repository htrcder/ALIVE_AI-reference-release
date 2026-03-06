from __future__ import annotations

"""Goal1 interactive chat (claims-based, practical V2).

This tool keeps Phase1~8 untouched and adds a Goal1-only UX layer:
- INGEST: parse a simple claim like 'A는 B이다' and store it as GOAL1_CLAIM_V1
- ASK: parse a simple question like 'A는?' or 'A?' and answer ONLY from stored claims

Rules:
- No LLM, no web, no guessing.
- Deterministic: same slots log + same input => same output.
- Append-only slots log; replay is the source of truth.

Usage:
  python -m tools.goal1_chat_claims
  python -m tools.goal1_chat_claims --base artifacts/goal1

Input rules:
- '?' suffix => ASK, otherwise INGEST
- Prefix '?': force ASK
- Prefix '+': force INGEST
"""

import argparse
from pathlib import Path
import sys

from src.goal1.claims_v2 import ingest_claim, ask_claims
from src.goal1.constants import SLOTS_PATH, TURNS_PATH


def _infer_mode(line: str) -> str:
    s = line.strip()
    if not s:
        return "EMPTY"
    if s.startswith("?"):
        return "ASK"
    if s.startswith("+"):
        return "INGEST"
    if s.endswith("?"):
        return "ASK"
    return "INGEST"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="goal1_chat_claims")
    p.add_argument("--base", default=None, help="Base dir for Goal1 SSOT")
    p.add_argument("--slots-path", default=None, help="Override slots_goal1.log path")
    p.add_argument("--turns-path", default=None, help="Override turns_goal1.log path")
    args = p.parse_args(argv)

    if args.slots_path:
        slots_path = Path(args.slots_path)
    elif args.base:
        slots_path = Path(args.base) / Path(SLOTS_PATH).name
    else:
        slots_path = Path(SLOTS_PATH)

    if args.turns_path:
        turns_path = Path(args.turns_path)
    elif args.base:
        turns_path = Path(args.base) / Path(TURNS_PATH).name
    else:
        turns_path = Path(TURNS_PATH)

    print("[goal1_chat_claims] interactive INGEST/ASK (claims)")
    print(f"[paths] slots={slots_path} turns={turns_path}")
    print("[rules] '?' suffix = ASK, otherwise INGEST. '/exit' to quit.")

    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\n[bye]")
            return 0

        s = line.strip()
        if not s:
            continue
        if s in {"/exit", "/quit"}:
            print("[bye]")
            return 0
        if s in {"/help", "help", "?"}:
            print(
                "Commands:\n"
                "  +<text>  force INGEST\n"
                "  ?<text>  force ASK\n"
                "  <text>?  ASK (suffix '?')\n"
                "  <text>   INGEST (pattern: A는 B이다)\n"
                "  /exit    quit\n"
            )
            continue

        mode = _infer_mode(s)
        payload = s
        if payload.startswith("?") or payload.startswith("+"):
            payload = payload[1:].lstrip()

        try:
            if mode == "INGEST":
                cid = ingest_claim(payload, slots_path=slots_path)
                print(f"[INGEST:OK] claim_id={cid}")
            elif mode == "ASK":
                r = ask_claims(payload, slots_path=slots_path, turns_path=turns_path)
                print(r.answer_text)
                print(f"[answer_hash] {r.answer_hash}")
            else:
                continue
        except Exception as e:
            print(f"[FAIL] {type(e).__name__}: {e}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
