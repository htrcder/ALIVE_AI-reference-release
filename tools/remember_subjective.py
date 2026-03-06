from __future__ import annotations

import argparse
from pathlib import Path

from src.goal2LLM.subjective_store import put_subjective_claim


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=".tmp", help="SSOT base dir (default: .tmp)")
    ap.add_argument("--topic", required=True)
    ap.add_argument("--statement", required=True)
    ap.add_argument("--kind", default="PREFERENCE")
    ap.add_argument("--polarity", default="UNKNOWN")
    ap.add_argument("--confidence-milli", type=int, default=1000)
    ap.add_argument("--user-id", default="USER_LOCAL_DEFAULT")
    args = ap.parse_args()

    slot = put_subjective_claim(
        base=Path(args.base),
        topic=args.topic,
        statement=args.statement,
        kind=args.kind,
        polarity=args.polarity,
        confidence_milli=args.confidence_milli,
        user_id=args.user_id,
        input_ref="cli",
    )
    print(f"OK: remembered slot={slot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())