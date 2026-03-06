from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.goal1.ask import ask
from src.goal1.ingest import ingest_export
from src.goal1.constants import SLOTS_PATH, TURNS_PATH


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="goal1_cli")
    p.add_argument("--mode", choices=["ASK", "INGEST"], required=True)
    p.add_argument("--text", help="ASK question text")
    p.add_argument("--export-json", help="INGEST exportv5 json string or @file.json")

    # ✅ 테스트/운영 분리를 위한 경로 주입 옵션
    p.add_argument("--slots-path", default=str(SLOTS_PATH))
    p.add_argument("--turns-path", default=str(TURNS_PATH))

    args = p.parse_args(argv)

    slots_path = Path(args.slots_path)
    turns_path = Path(args.turns_path)

    if args.mode == "ASK":
        if args.text is None:
            print("[FAIL] --text required for ASK", file=sys.stderr)
            return 2
        r = ask(args.text, slots_path=slots_path, turns_path=turns_path)
        print(r.answer_text)
        return 0

    if args.mode == "INGEST":
        if args.export_json is None:
            print("[FAIL] --export-json required for INGEST", file=sys.stderr)
            return 2

        raw = args.export_json
        if raw.startswith("@"):
            path = raw[1:]
            raw = open(path, "r", encoding="utf-8").read()

        export = json.loads(raw)

        # ✅ ingest_export는 현재 SLOTS_PATH에 기록하므로,
        # 이번 단계에서는 "운영 SSOT"만 쓰는 것으로 두고,
        # 테스트는 tmp dir에서만 돌리기 위해 ingest_export를 경로 주입 가능하게 만드는 작업을 다음 단계로 미룬다.
        h = ingest_export(export, slots_path=slots_path)
        print(h)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
