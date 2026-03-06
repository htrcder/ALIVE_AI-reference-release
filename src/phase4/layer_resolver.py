from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Tuple


@dataclass(frozen=True)
class Candidate:
    layer: int
    a: int
    t_bake: int
    key: str = ""  # 결정론 tie-break용


class LayerResolver:
    @staticmethod
    def layer_weight(layer: int) -> int:
        if layer == 0:
            return 2
        if layer == 1:
            return 1
        return 0

    @classmethod
    def score(cls, c: Candidate, t_now: int) -> float:
        lw = cls.layer_weight(c.layer)
        a_conf = float(c.a) / 255.0
        dt = (t_now - c.t_bake) + 1
        if dt <= 0:
            dt = 1
        time_term = 1.0 / float(dt)
        return (lw * 10.0) + a_conf + time_term

    @classmethod
    def resolve(cls, candidates: Iterable[Candidate], t_now: int) -> Optional[Candidate]:
        cands: List[Candidate] = list(candidates)
        if not cands:
            return None

        # 1) Rumor(A<0x80) 제외(가능하면)
        filtered = [c for c in cands if c.a >= 0x80]
        if filtered:
            cands = filtered

        # 2) Non-Inversion Guard: Fact(A>=0xC0) 존재 + <0xC0 존재 → Fact만 유지
        has_fact = any(c.a >= 0xC0 for c in cands)
        has_below_fact = any(c.a < 0xC0 for c in cands)
        if has_fact and has_below_fact:
            cands = [c for c in cands if c.a >= 0xC0]

        # 3) score 최대 + tie-break(결정론)
        best: Optional[Candidate] = None
        best_tuple: Optional[Tuple[float, int, int, int, str]] = None

        for c in cands:
            s = cls.score(c, t_now)
            tup = (
                s,                         # desc
                c.a,                       # desc
                cls.layer_weight(c.layer), # desc
                c.t_bake,                  # desc
                c.key or "",               # asc
            )

            if best is None:
                best = c
                best_tuple = tup
                continue

            assert best_tuple is not None

            if (tup[0], tup[1], tup[2], tup[3]) > (best_tuple[0], best_tuple[1], best_tuple[2], best_tuple[3]):
                best = c
                best_tuple = tup
            elif (tup[0], tup[1], tup[2], tup[3]) == (best_tuple[0], best_tuple[1], best_tuple[2], best_tuple[3]):
                if tup[4] < best_tuple[4]:
                    best = c
                    best_tuple = tup

        return best
