from __future__ import annotations

"""Goal1 interactive chat (INGEST/ASK) with minimal friction.

Goal1 definition (per docs):
- INGEST: user gives a natural-language claim/sentence -> deterministically converted to ExportV5
          -> appended to Goal1 SSOT (slots_goal1.log + zshard via ingest path)
- ASK: user asks a question -> answered ONLY from replayed Goal1 slots state (no web, no guessing)

This tool is intentionally small and **adds no new semantics**.
It only wires existing primitives into an interactive REPL.

Usage:
  python -m tools.goal1_chat
  python -m tools.goal1_chat --base artifacts/goal1

Notes:
- We treat lines ending with '?' as ASK; everything else as INGEST.
- To force ASK, prefix with '?' (e.g. '? 고양이는')
- To force INGEST, prefix with '+' (e.g. '+ 고양이는 동물이다')
"""

import argparse
from pathlib import Path
import sys

from src.extract import extract
from src.goal1.ask import ask
from src.goal1.ingest import ingest_export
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
    p = argparse.ArgumentParser(prog="goal1_chat")
    p.add_argument(
        "--base",
        default=None,
        help="Base dir for Goal1 SSOT. Defaults to src.goal1.constants paths.",
    )
    p.add_argument(
        "--slots-path",
        default=None,
        help="Override slots_goal1.log path (highest priority)",
    )
    p.add_argument(
        "--turns-path",
        default=None,
        help="Override turns_goal1.log path (highest priority)",
    )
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

    print("[goal1_chat] interactive INGEST/ASK")
    print(f"[paths] slots={slots_path} turns={turns_path}")
    print("[rules] '?' suffix = ASK, otherwise INGEST. '/exit' to quit.")

    while True:
        try:
            line = input("> ")
        except EOFError:
            print("\n[bye]")
            return 0
        except KeyboardInterrupt:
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
                "  <text>   INGEST\n"
                "  /exit    quit\n"
            )
            continue

        mode = _infer_mode(s)
        if mode == "EMPTY":
            continue

        # Strip force prefixes
        payload = s
        if payload.startswith("?") or payload.startswith("+"):
            payload = payload[1:].lstrip()

        try:
            if mode == "INGEST":
                exportv5 = extract(payload)
                h = ingest_export(exportv5, slots_path=slots_path)
                print(f"[INGEST:OK] slot_hash={h}")
            else:
                r = ask(payload, slots_path=slots_path, turns_path=turns_path)
                print(f"[ASK] {r.answer_text}  (answer_hash={r.answer_hash})")
        except Exception as e:
            print(f"[FAIL] {type(e).__name__}: {e}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
