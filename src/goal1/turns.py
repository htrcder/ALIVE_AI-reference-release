from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.goal1.safe_append import safe_append_line


@dataclass(frozen=True)
class TurnHashes:
    in_hash: str
    out_hash: str


def append_turn_hashes(turns_path: Path, t: TurnHashes) -> None:
    """
    turns_goal1.log 규칙:
    - 원문 저장 금지: 해시만 저장
    - 포맷 고정: IN\t<hex>\tOUT\t<hex>
    """
    line = f"IN\t{t.in_hash}\tOUT\t{t.out_hash}"
    safe_append_line(turns_path, line)
