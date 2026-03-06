from __future__ import annotations

import argparse
from pathlib import Path


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="dense_questions.txt")
    p.add_argument("--size", type=int, default=10)
    args = p.parse_args(argv)

    out = Path(args.out)

    lines = []

    # linear chain
    for i in range(args.size - 1):
        lines.append(f"path? ({i},{i}) -> ({i+1},{i+1})")

    # long jump
    lines.append(f"path? (0,0) -> ({args.size-1},{args.size-1})")

    # cross link
    if args.size >= 5:
        lines.append("path? (1,1) -> (4,4)")
        lines.append("path? (2,2) -> (5,5)")

    out.write_text("\n".join(lines), encoding="utf-8")

    print(f"OK wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
