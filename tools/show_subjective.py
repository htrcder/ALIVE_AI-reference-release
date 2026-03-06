from __future__ import annotations

import argparse
from pathlib import Path

from src.goal2LLM.subjective_store import get_subjective_hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=".tmp")
    ap.add_argument("--q", required=True, help="substring query")
    ap.add_argument("--user-id", default="USER_LOCAL_DEFAULT")
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    hits = get_subjective_hits(base=Path(args.base), query=args.q, user_id=args.user_id, limit=args.limit)
    for h in hits:
        print(h.to_json())
    print(f"OK: hits={len(hits)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())