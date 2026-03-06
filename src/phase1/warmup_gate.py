# src/phase1/warmup_gate.py
from __future__ import annotations

from typing import Callable, Optional, Set

from src.phase1.gating import decide
from src.phase1.warmup import BakeRecord, WarmupResult, warmup_loop

def run_warmup_if_allowed(
    cs: float,
    extracted_entities: list[str],
    known_entities: Set[str],
    *,
    baker_1hop: Callable[[str], Optional[BakeRecord]],
    storage_put: Callable[[BakeRecord], None],
) -> WarmupResult | None:
    d = decide(cs)
    if d.cs < 0.2:
        # 명세: warm-up 포함 전부 실행 금지
        return None
    return warmup_loop(
        extracted_entities=extracted_entities,
        known_entities=known_entities,
        baker_1hop=baker_1hop,
        storage_put=storage_put,
    )
