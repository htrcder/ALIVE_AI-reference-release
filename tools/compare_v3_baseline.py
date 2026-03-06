import argparse
from collections import Counter
from pathlib import Path


def load_counts(tsv_path: Path) -> Counter:
    lines = tsv_path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise SystemExit(f"empty tsv: {tsv_path}")

    # expected header: idx\tstatus\tcause\treason_detail\tquestion
    header = lines[0].split("\t")
    if len(header) < 5 or header[:5] != ["idx", "status", "cause", "reason_detail", "question"]:
        raise SystemExit(f"bad header in {tsv_path}: {lines[0]!r}")

    c = Counter()
    for ln in lines[1:]:
        if not ln.strip():
            continue
        cols = ln.split("\t")
        if len(cols) < 3:
            continue
        status = cols[1].strip()
        cause = cols[2].strip()
        # normalize
        key = cause if cause else status
        c[key] += 1
    return c


def main() -> int:
    ap = argparse.ArgumentParser("compare-v3-baseline")
    ap.add_argument("--base", required=True, help="baseline tsv path (old)")
    ap.add_argument("--new", required=True, help="new tsv path (new)")
    args = ap.parse_args()

    base = load_counts(Path(args.base))
    new = load_counts(Path(args.new))

    keys = sorted(set(base.keys()) | set(new.keys()))
    print("cause\tbase\tnew\tdelta")
    for k in keys:
        b = base.get(k, 0)
        n = new.get(k, 0)
        d = n - b
        print(f"{k}\t{b}\t{n}\t{d}")

    # summary
    b_ok = base.get("OK", 0)
    n_ok = new.get("OK", 0)
    print("")
    print(f"OK base={b_ok} new={n_ok} delta={n_ok - b_ok}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
