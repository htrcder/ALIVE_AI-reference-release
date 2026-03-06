from __future__ import annotations

from pathlib import Path

import pytest

from src.goal1.safe_append import safe_append_line

def test_goal1_safe_append_is_append_only(tmp_path: Path) -> None:
    p = tmp_path / "slots_goal1.log"

    safe_append_line(p, "PUT\tk1\tv1")
    safe_append_line(p, "PUT\tk2\tv2")

    content = p.read_text(encoding="utf-8").splitlines()
    assert content == ["PUT\tk1\tv1", "PUT\tk2\tv2"]

def test_goal1_safe_append_rejects_multiline(tmp_path: Path) -> None:
    p = tmp_path / "slots_goal1.log"
    with pytest.raises(ValueError):
        safe_append_line(p, "BAD\nLINE")
