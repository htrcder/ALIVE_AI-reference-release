from __future__ import annotations

import argparse
from pathlib import Path


def _line_path(a: tuple[int, int], b: tuple[int, int]) -> str:
    return f"path? ({a[0]},{a[1]}) -> ({b[0]},{b[1]})"


def _line_plain(a: tuple[int, int], b: tuple[int, int]) -> str:
    return f"{a[0]},{a[1]} to {b[0]},{b[1]}"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="gen_real_questions_v3", add_help=True)
    p.add_argument("--out-all", default="real_questions_v3_all.txt", help="all questions file")
    p.add_argument("--out-cover", default="real_questions_v3_cover.txt", help="coverage-only questions file")
    p.add_argument("--n-per-comp", type=int, default=30, help="size per component (>=10 recommended)")
    args = p.parse_args(argv)

    out_all = Path(args.out_all)
    out_cover = Path(args.out_cover)

    n = max(10, int(args.n_per_comp))

    # 3 disconnected components by coordinate ranges
    compA = [(i, i) for i in range(0, n)]
    compB = [(100 + i, 100 + i) for i in range(0, n)]
    compC = [(200 + i, 200 + i) for i in range(0, n)]

    cover_lines: list[str] = []
    all_lines: list[str] = []

    # COVER: only intra-component edges (so auto_cover creates multiple comps/shards)
    for comp in (compA, compB, compC):
        for i in range(len(comp) - 1):
            cover_lines.append(_line_path(comp[i], comp[i + 1]))

    # ALL: OK samples (intra-component)
    for comp in (compA, compB, compC):
        for i in range(min(10, len(comp) - 1)):
            a, b = comp[i], comp[i + 1]
            all_lines.append(_line_path(a, b))
            all_lines.append(_line_plain(a, b))

    # ALL: DIFFERENT_SHARD samples (cross-component; both coords exist in coverage but different comps)
    # If auto_cover maps each component to different shard, these become DIFFERENT_SHARD.
    cross_pairs = [
        (compA[0], compB[0]),
        (compA[-1], compC[0]),
        (compB[-1], compC[-1]),
        (compA[n // 2], compB[n // 2]),
        (compB[n // 3], compC[n // 3]),
        (compA[n // 4], compC[n // 4]),
    ]
    for a, b in cross_pairs:
        all_lines.append(_line_path(a, b))

    # ALL: NO_ROUTE_BOTH samples (coords not present in coverage at all)
    nocover = [(-1, -1), (999, 999), (12345, 12345), (77, 77)]
    for a in nocover:
        all_lines.append(_line_path(a, (0, 0)))     # start missing
        all_lines.append(_line_path((0, 0), a))     # target missing

    # ALL: NO_COORDS samples
    all_lines += [
        "hello",
        "what is this system",
        "explain the kernel",
        "route please",
    ]

    out_cover.write_text("\n".join(cover_lines) + "\n", encoding="utf-8")
    out_all.write_text("\n".join(all_lines) + "\n", encoding="utf-8")

    print(f"OK wrote {out_cover} lines={len(cover_lines)} (coverage-only; 3 components)")
    print(f"OK wrote {out_all} lines={len(all_lines)} (mixed: OK/DIFFERENT_SHARD/NO_ROUTE_BOTH/NO_COORDS)")
    print("")
    print("Next (recommended):")
    print(f"  python -m tools.auto_cover_from_questions --questions {out_cover} --out .tmp/real_split_rules_v3.log")
    print(f"  python -m tools.run_questions_file --file {out_all} --split-rules .tmp/real_split_rules_v3.log --replay --out .tmp/real_report_v3.tsv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
