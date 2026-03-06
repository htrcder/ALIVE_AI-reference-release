# src/phase2/replay_index.py
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional

@dataclass
class ReplayIndex:
    """
    SSOT: slots.log replay 결과로 slot_id -> offset을 복원한다.
    registry는 이걸 캐시한 것뿐.
    """
    slot_to_offset: Dict[int, int] = field(default_factory=dict)

    def get_offset(self, slot_id: int) -> Optional[int]:
        return self.slot_to_offset.get(slot_id)

class SlotsLogReplay:
    """
    최소 포맷(Phase2 Week1 스텁):
      {"t":"PUT","slot":123,"off":4096}
      {"t":"DEL","slot":123}  # 삭제면 맵에서 제거
    JSONL. 마지막 줄 파싱 실패 시 partial tail ignore.
    """
    def __init__(self, path: Path):
        self.path = Path(path)

    def replay(self) -> ReplayIndex:
        idx = ReplayIndex()
        if not self.path.exists():
            return idx

        with open(self.path, "rb") as f:
            for raw in f:
                try:
                    rec = json.loads(raw.decode("utf-8"))
                except Exception:
                    break

                t = rec.get("t")
                if t == "PUT":
                    slot = int(rec["slot"])
                    off = int(rec["off"])
                    idx.slot_to_offset[slot] = off
                elif t == "DEL":
                    slot = int(rec["slot"])
                    idx.slot_to_offset.pop(slot, None)
        return idx
