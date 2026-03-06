from __future__ import annotations

import argparse
from pathlib import Path


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="real_questions_v2.txt")
    p.add_argument("--n", type=int, default=100)
    args = p.parse_args(argv)

    out = Path(args.out)

    lines: list[str] = []

    # Mix formats deterministically
    for i in range(args.n):
        a = (i, i)
        b = (i + 1, i + 1)

        mode = i % 3
        if mode == 0:
            lines.append(f"path? ({a[0]},{a[1]}) -> ({b[0]},{b[1]})")
        elif mode == 1:
            lines.append(f"path? [{a[0]},{a[1]}] -> [{b[0]},{b[1]}]")
        else:
            lines.append(f"{a[0]},{a[1]} to {b[0]},{b[1]}")

    # Add a few long jumps
    lines.append("check (0,0) -> (50,50)")
    lines.append("check [10,10] -> [90,90]")
    lines.append("0,0 -> 99,99")

    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK wrote {out} lines={len(lines)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
