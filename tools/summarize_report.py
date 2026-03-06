from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="summarize_report", add_help=True)
    p.add_argument("--file", required=True, help="tsv report path (from tools.run_questions_file)")
    p.add_argument("--top", type=int, default=10, help="top N causes")
    p.add_argument("--samples", type=int, default=3, help="samples per cause")
    args = p.parse_args(argv)

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"missing file: {path}")

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines:
        raise SystemExit("empty report")

    header = lines[0].split("\t")
    # expected: idx status cause reason_detail question
    try:
        i_status = header.index("status")
        i_cause = header.index("cause")
        i_detail = header.index("reason_detail")
        i_q = header.index("question")
    except ValueError:
        raise SystemExit(f"unexpected header: {header}")

    counts = defaultdict(int)
    samples = defaultdict(list)

    for ln in lines[1:]:
        cols = ln.split("\t")
        if len(cols) <= max(i_status, i_cause, i_detail, i_q):
            continue
        status = cols[i_status].strip()
        cause = cols[i_cause].strip()
        detail = cols[i_detail].strip()
        q = cols[i_q].strip()

        key = f"{status}:{cause}"
        counts[key] += 1
        if len(samples[key]) < args.samples:
            samples[key].append((q, detail))

    # sort by count desc
    ordered = sorted(counts.items(), key=lambda x: (-x[1], x[0]))

    print(f"[report] {path}")
    print("")
    print("== Counts (top) ==")
    for k, c in ordered[: args.top]:
        print(f"{k}\t{c}")

    print("")
    print("== Samples ==")
    for k, c in ordered[: args.top]:
        print(f"\n[{k}] count={c}")
        for q, d in samples[k]:
            print(f"- Q: {q}")
            print(f"  D: {d}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
