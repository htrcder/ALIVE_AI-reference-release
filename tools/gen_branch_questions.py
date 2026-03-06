from __future__ import annotations

import argparse
from pathlib import Path


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="branch_questions.txt")
    p.add_argument("--n", type=int, default=30)
    args = p.parse_args(argv)

    out = Path(args.out)

    lines: list[str] = []

    # 같은 start에서 target만 바꾸며 분기 케이스(비용/판결이 흔들릴 여지)
    # (i,i) -> (i, i+1), (i,i) -> (i+1, i)
    for i in range(args.n):
        lines.append(f"path? ({i},{i}) -> ({i},{i+1})")
        lines.append(f"path? ({i},{i}) -> ({i+1},{i})")

    # 장거리 + 근거리 섞기
    lines.append(f"path? (0,0) -> ({args.n},{args.n})")
    lines.append(f"path? (1,1) -> ({args.n},{args.n})")
    lines.append(f"path? (0,0) -> (1,1)")

    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK wrote {out} lines={len(lines)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
