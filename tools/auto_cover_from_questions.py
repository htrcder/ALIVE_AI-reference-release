from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, Tuple, List

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import parse_two_coords

Coord = Tuple[int, int]


class DSU:
    def __init__(self) -> None:
        self.parent: Dict[Coord, Coord] = {}
        self.rank: Dict[Coord, int] = {}

    def add(self, x: Coord) -> None:
        if x not in self.parent:
            self.parent[x] = x
            self.rank[x] = 0

    def find(self, x: Coord) -> Coord:
        self.add(x)
        # path compression
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: Coord, b: Coord) -> None:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return
        # union by rank
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        elif self.rank[ra] > self.rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            self.rank[ra] += 1


def _component_key(coords: List[Coord]) -> Coord:
    # deterministic component ordering key: min coord lexicographically
    return min(coords)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="auto-cover")
    p.add_argument("--questions", required=True, help="questions.txt (one per line)")
    p.add_argument("--out", default=".tmp/auto_split_rules.log", help="output split_rules.log path (default: .tmp/auto_split_rules.log)")
    p.add_argument("--shard-base", type=int, default=100, help="first shard id")
    args = p.parse_args(argv)

    qfile = Path(args.questions)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    dsu = DSU()
    seen_coords: List[Coord] = []

    for line in qfile.read_text(encoding="utf-8", errors="ignore").splitlines():
        coords2 = parse_two_coords(line)
        if not coords2:
            continue
        a, b = coords2
        dsu.union(a, b)
        seen_coords.append(a)
        seen_coords.append(b)

    # unique coords
    uniq = sorted(set(seen_coords))

    # group by root
    groups: Dict[Coord, List[Coord]] = {}
    for c in uniq:
        r = dsu.find(c)
        groups.setdefault(r, []).append(c)

    # deterministic ordering of components
    components = sorted(groups.values(), key=_component_key)

    # overwrite output (fresh log)
    if out.exists():
        out.unlink()

    log = SplitRulesLog(out)

    shard = int(args.shard_base)
    for comp in components:
        for (x, y) in sorted(comp):
            log.append_split(x, y, shard)
        shard += 1

    print(f"OK auto coverage generated: out={out} comps={len(components)} coords={len(uniq)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
