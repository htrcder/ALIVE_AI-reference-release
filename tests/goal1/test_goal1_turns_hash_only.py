from __future__ import annotations

from pathlib import Path

import pytest

from src.goal1.hashutil import sha256_hex
from src.goal1.turns import TurnHashes, append_turn_hashes


def test_turns_log_hash_only_format(tmp_path: Path) -> None:
    turns = tmp_path / "turns_goal1.log"

    inp = "user raw text must NOT be stored"
    out = "assistant raw text must NOT be stored"

    t = TurnHashes(in_hash=sha256_hex(inp), out_hash=sha256_hex(out))
    append_turn_hashes(turns, t)

    line = turns.read_text(encoding="utf-8").strip()

    # 원문이 들어가면 즉시 실패
    assert inp not in line
    assert out not in line

    # 포맷 고정 확인
    parts = line.split("\t")
    assert parts[0] == "IN"
    assert len(parts[1]) == 64  # sha256 hex length
    assert parts[2] == "OUT"
    assert len(parts[3]) == 64


def test_turns_log_rejects_newline_in_hash(tmp_path: Path) -> None:
    turns = tmp_path / "turns_goal1.log"
    with pytest.raises(ValueError):
        append_turn_hashes(turns, TurnHashes(in_hash="a\nb", out_hash="c"))
