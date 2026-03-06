from __future__ import annotations

from typing import Dict, Tuple
from dataclasses import dataclass

from src.phase3.logic_map_builder import NodeMeta


@dataclass(frozen=True)
class MetaProvider:
    """
    지금은 '임시 메타 공급자' 파일.
    다음 단계에서 store 메타데이터를 여기로 연결할 거임.
    """
    meta: Dict[Tuple[int, int], NodeMeta]

    def get(self, x: int, y: int) -> NodeMeta | None:
        return self.meta.get((x, y))
