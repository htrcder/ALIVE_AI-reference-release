from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Goal1Paths:
    """
    V3 전용: base 디렉터리 하위에 goal1 SSOT 3종을 둔다.
    - zbin: payload SSOT
    - slots.log: history SSOT (offset index)
    - turns.log: (V3 테스트 범위 밖이지만 자리만 잡아둠)
    """
    base: Path

    @property
    def zbin_path(self) -> Path:
        return self.base / "zshard_goal1.zbin"

    @property
    def slots_path(self) -> Path:
        return self.base / "slots_goal1.log"

    @property
    def turns_path(self) -> Path:
        return self.base / "turns_goal1.log"

    # 문서/유저가 실수로 zbin_p 같은 이름을 써도 안 깨지게 alias 제공
    @property
    def zbin_p(self) -> Path:
        return self.zbin_path
