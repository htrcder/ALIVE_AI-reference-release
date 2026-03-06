from __future__ import annotations

"""Generate a deterministic temporary split_rules.log for CLI scenario testing.

Why:
- Phase4 connectivity in v1.2 depends on "same shard" neighborhood.
- Many UNKNOWN(disconnected) cases are simply missing shard routing coverage.

This script writes split_rules.log with CRC'd SPLITv1 lines via SplitRulesLog.
SSOT note:
- This file is a *test fixture* only. It does not modify any zbin/slots SSOT.
"""

import argparse
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="make-tmp-split-rules")
    p.add_argument("--out", default=".tmp/tmp_split_rules.log", help="output split_rules.log path")
    p.add_argument("--shard", type=int, default=7, help="shard_id to assign")
    p.add_argument("--coords", nargs="*", default=["1,1", "2,2"], help="coords like x,y (space-separated)")
    args = p.parse_args(argv)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Deterministic rebuild: always overwrite
    if out.exists():
        out.unlink()

    log = SplitRulesLog(out)

    for item in args.coords:
        if "," not in item:
            raise SystemExit(f"bad coord '{item}' (expected x,y)")
        xs, ys = item.split(",", 1)
        x = int(xs.strip())
        y = int(ys.strip())
        log.append_split(x, y, int(args.shard))

    print(f"OK wrote {out} (shard={args.shard}, n={len(args.coords)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
