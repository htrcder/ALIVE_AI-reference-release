from __future__ import annotations

"""Diagnose UNKNOWN:disconnected cases deterministically.

It prints:
- parsed start/target coords
- shard routing (from split_rules.log)
- quick reason: missing route vs different shard

No writes.
"""

import argparse
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import parse_two_coords


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="diag-disconnected")
    p.add_argument("--split-rules", default="split_rules.log", help="split_rules.log path")
    p.add_argument("question", nargs="+", help="question text containing two coords")
    args = p.parse_args(argv)

    q = " ".join(args.question).strip()
    coords = parse_two_coords(q)
    if coords is None:
        print("NO_COORDS")
        return 2

    (sx, sy), (tx, ty) = coords

    idx = SplitRulesLog(Path(args.split_rules)).replay()
    ss = idx.get_shard(sx, sy)
    ts = idx.get_shard(tx, ty)

    print(f"start=({sx},{sy}) shard={ss}")
    print(f"target=({tx},{ty}) shard={ts}")

    if ss == 0 and ts == 0:
        print("cause=NO_ROUTE_BOTH (split_rules coverage missing)")
        return 0
    if ss == 0:
        print("cause=NO_ROUTE_START")
        return 0
    if ts == 0:
        print("cause=NO_ROUTE_TARGET")
        return 0
    if ss != ts:
        print("cause=DIFFERENT_SHARD (Phase4 connectivity is same-shard based)")
        return 0

    print("cause=SAME_SHARD (if still disconnected, check virtual edges / winner filtering)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
