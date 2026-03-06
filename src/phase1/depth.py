# src/phase1/depth.py
from __future__ import annotations

import math

def clamp_depth(d: int) -> int:
    if d < 1:
        return 1
    if d > 6:
        return 6
    return d

def compute_depth(global_idf: float, alpha: float = 1.0) -> int:
    """
    depth = int(log(Global_IDF) * alpha)
    범위: 1..6
    """
    gidf = float(global_idf)
    if gidf <= 0.0:
        return 1
    v = int(math.log(gidf) * float(alpha))
    return clamp_depth(v)
