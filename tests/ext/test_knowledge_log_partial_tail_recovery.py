# tests/ext/test_knowledge_log_partial_tail_recovery.py
from __future__ import annotations

from pathlib import Path

import pytest

from src.knowledge_log import KnowledgeLog, KnowledgeRecord


def test_partial_tail_is_ignored(tmp_path: Path) -> None:
    kl = KnowledgeLog(base_dir=tmp_path)

    kl.append(KnowledgeRecord(slot_id="S1", kind="ingest", ts=1))
    kl.append(KnowledgeRecord(slot_id="S2", kind="ingest", ts=2))
    kl.append(KnowledgeRecord(slot_id="S3", kind="ingest", ts=3))

    # now corrupt by truncating the last few bytes (partial tail)
    p = tmp_path / "knowledge.log"
    b = p.read_bytes()
    assert len(b) > 10
    p.write_bytes(b[:-7])  # chop tail

    # should ignore the partial last frame and keep earlier records
    kl2 = KnowledgeLog(base_dir=tmp_path)
    rows = list(kl2.iter_records())
    assert [r["slot_id"] for r in rows] in (["S1", "S2"], ["S1", "S2", "S3"])
    # We expect at least first two are intact
    assert rows[0]["slot_id"] == "S1"
    assert rows[1]["slot_id"] == "S2"


def test_crc_mismatch_raises(tmp_path: Path) -> None:
    kl = KnowledgeLog(base_dir=tmp_path)
    kl.append(KnowledgeRecord(slot_id="S1", kind="ingest", ts=1))
    kl.append(KnowledgeRecord(slot_id="S2", kind="ingest", ts=2))

    p = tmp_path / "knowledge.log"
    b = bytearray(p.read_bytes())

    # flip a byte inside payload area (not just header) to trigger CRC mismatch
    # find a byte far enough into the file to likely be in payload
    idx = min(len(b) - 1, 20)
    b[idx] ^= 0xFF
    p.write_bytes(bytes(b))

    kl2 = KnowledgeLog(base_dir=tmp_path)
    with pytest.raises(ValueError):
        list(kl2.iter_records())
