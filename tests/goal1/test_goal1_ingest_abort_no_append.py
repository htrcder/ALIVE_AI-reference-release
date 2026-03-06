from __future__ import annotations

from pathlib import Path
import pytest

from src.goal1.ingest import ingest_export


def _file_size(p: Path) -> int:
    return p.stat().st_size if p.exists() else 0


def test_ingest_abort_does_not_append_on_failure(tmp_path: Path) -> None:
    slots = tmp_path / "slots_goal1.log"
    before = _file_size(slots)

    with pytest.raises(Exception):
        ingest_export({"illegal": "schema"}, slots_path=slots)

    after = _file_size(slots)
    assert after == before
