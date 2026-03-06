# src/phase1/warmup.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Set


@dataclass
class WarmupResult:
    unknown_entities: List[str]
    bake_requests: List[str]


def detect_black_holes(
    extracted_entities: Iterable[str],
    known_entities: Set[str],
) -> WarmupResult:
    """
    extracted_entities 중 known_entities에 없는 것 = Black Hole
    """
    unknown = []
    for e in extracted_entities:
        if e not in known_entities:
            unknown.append(e)

    # 1-hop 정의 bake 요청 (데이터 구조만 생성)
    bake = [f"DEFINE::{e}" for e in unknown]

    return WarmupResult(
        unknown_entities=unknown,
        bake_requests=bake,
    )


from dataclasses import dataclass
from typing import Callable, Dict, Optional, Set

@dataclass
class BakeRecord:
    entity: str
    definition: str

def warmup_loop(
    extracted_entities: list[str],
    known_entities: Set[str],
    *,
    baker_1hop: Callable[[str], Optional[BakeRecord]],
    storage_put: Callable[[BakeRecord], None],
) -> WarmupResult:
    """
    unknown_entities에 대해 baker_1hop 호출 → 성공하면 storage_put으로 반영.
    실패(None)면 storage에 아무것도 넣지 않는다(거짓 생성 금지).
    """
    res = detect_black_holes(extracted_entities, known_entities)

    for req in res.bake_requests:
        # req format: DEFINE::<entity>
        _, entity = req.split("::", 1)
        baked = baker_1hop(entity)
        if baked is None:
            continue
        storage_put(baked)
        # 성공한 엔티티는 known으로 간주(다음 단계에서 blackhole 제거됨)
        known_entities.add(entity)

    return res
