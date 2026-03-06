# tests/ext/test_knowledge_log_append_and_replay.py
from __future__ import annotations

from pathlib import Path

import pytest

from src.knowledge_log import KnowledgeLog, KnowledgeRecord


def test_knowledge_log_append_and_replay(tmp_path: Path) -> None:
    kl = KnowledgeLog(base_dir=tmp_path)

    # append 3 deterministic records
    kl.append(KnowledgeRecord(slot_id="S1", kind="ingest", ts=1, shard=0, meta={"h": "a"}))
    kl.append(KnowledgeRecord(slot_id="S2", kind="ingest", ts=2, shard=0, meta={"h": "b"}))
    kl.append(KnowledgeRecord(slot_id="S3", kind="ingest", ts=3, shard=1, meta={"h": "c"}))

    # replay(read) must be deterministic and ordered
    rows1 = list(kl.iter_records())
    assert [r["slot_id"] for r in rows1] == ["S1", "S2", "S3"]
    assert [r["ts"] for r in rows1] == [1, 2, 3]
    assert rows1[0]["meta"]["h"] == "a"
    assert rows1[2]["shard"] == 1

    # new instance should replay the same
    kl2 = KnowledgeLog(base_dir=tmp_path)
    rows2 = list(kl2.iter_records())
    assert rows2 == rows1


def test_knowledge_log_banned_keys_rejected(tmp_path: Path) -> None:
    kl = KnowledgeLog(base_dir=tmp_path)

    # banned key 'text' should be rejected at append time
    with pytest.raises(ValueError):
        kl.append({"slot_id": "S1", "kind": "ingest", "ts": 1, "text": "nope"})

    # missing required fields rejected
    with pytest.raises(ValueError):
        kl.append({"slot_id": "S1", "kind": "ingest"})  # ts missing

    # tombstone and is_null cannot both be true
    with pytest.raises(ValueError):
        kl.append({"slot_id": "S1", "kind": "ingest", "ts": 1, "tombstone": True, "is_null": True})
