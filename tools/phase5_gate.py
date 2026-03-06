from __future__ import annotations

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import random
import sys
import time
from pathlib import Path
from dataclasses import dataclass
from typing import List

# Phase4 Reasoner + LogicMap 최소 구성으로 “결정론 호출”만 검증
from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta



@dataclass(frozen=True)
class Case:
    sx: int
    sy: int
    tx: int
    ty: int
    question: str
    winners_only: bool


def gen_cases(n: int, seed: int = 1337) -> List[Case]:
    rng = random.Random(seed)
    out: List[Case] = []
    for _ in range(n):
        sx = rng.randint(0, 63)
        sy = rng.randint(0, 63)
        tx = rng.randint(0, 63)
        ty = rng.randint(0, 63)
        q = "x"
        winners_only = bool(rng.randint(0, 1))
        out.append(Case(sx, sy, tx, ty, q, winners_only))
    return out


def build_reasoner() -> Reasoner:
    # 결정론 고정용 최소 그래프(단일 노드)
    nodes = ((0, 0),)
    edges = (type("E", (), {"x": 0, "y": 0, "shard_id": 0, "relation": "ROUTED_TO"})(),)
    adjacency = ((0, 0, 0),)
    node_meta = (NodeMeta(x=0, y=0, a=0xC0, t_bake=1, layer=1),)

    lm = LogicMap(nodes=nodes, edges=edges, adjacency=adjacency, node_meta=node_meta)
    return Reasoner(lm)


def run_once(r: Reasoner, cases: List[Case]) -> str:
    # 결과를 문자열로 직렬화(결정론 비교용)
    out = []
    for c in cases:
        ok = r.path_exists(c.sx, c.sy, c.tx, c.ty, question=c.question, winners_only=c.winners_only)
        out.append("1" if ok else "0")
    return "".join(out)


def _write_fail_log(seed: int, idx: int, case: Case, a: str, b: str, *, mode: str) -> None:
    log_path = Path("artifacts") / "phase5_fail.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    ts_ns = time.time_ns()
    with log_path.open("a", encoding="utf-8") as f:
        f.write(
            f"ts_ns={ts_ns} mode={mode} seed={seed} idx={idx} case={case} a={a} b={b}\n"
        )


def run_determinism_check(n: int, seed: int, *, mode: str, rounds: int) -> int:
    cases = gen_cases(n, seed=seed)

    t0 = time.perf_counter()

    baseline = run_once(build_reasoner(), cases)

    for _k in range(1, rounds):
        cur = run_once(build_reasoner(), cases)
        if cur != baseline:
            for i, (x, y) in enumerate(zip(baseline, cur)):
                if x != y:
                    print(f"[FAIL] nondeterministic at idx={i} seed={seed}")
                    print(f"[FAIL] case={cases[i]}")
                    _write_fail_log(seed, i, cases[i], x, y, mode=mode)
                    return 2

    dt = time.perf_counter() - t0
    print(f"[OK] phase5_gate determinism verified n={n} seed={seed} seconds={dt:.6f}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["deterministic", "stability", "sweep"], default="deterministic")
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1337)
    args = ap.parse_args()

    if args.mode == "deterministic":
        # 기존 동작(2회 비교) 유지
        return run_determinism_check(args.n, args.seed, mode=args.mode, rounds=2)

    if args.mode == "stability":
        return run_determinism_check(args.n, args.seed, mode=args.mode, rounds=5)

    if args.mode == "sweep":
        for n in [10_000, 20_000, 50_000, 100_000]:
            print(f"[SWEEP] running n={n}")
            rc = run_determinism_check(n, args.seed, mode=args.mode, rounds=5)
            if rc != 0:
                return rc
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
