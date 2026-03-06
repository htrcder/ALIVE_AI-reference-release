# src/phase1/pruning.py
from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class Candidate:
    node_id: str
    tag16: int        # 상위 16bit 카테고리 태그(스텁)
    density: float    # co-occurrence density (0..1)

def prune_candidates(
    candidates: list[Candidate],
    *,
    required_tag16: int,
    density_threshold: float = 0.15,
) -> list[Candidate]:
    """
    Phase1 Week3:
    - tag16 불일치면 즉시 폐기
    - density 낮으면 폐기
    """
    out = []
    for c in candidates:
        if c.tag16 != required_tag16:
            continue
        if c.density < density_threshold:
            continue
        out.append(c)
    return out
