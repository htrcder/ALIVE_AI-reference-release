from __future__ import annotations

import tempfile
from pathlib import Path

from src.knowledge_log import KnowledgeLog, KnowledgeRecord


def _fail(msg: str) -> None:
    print(f"[FAIL] {msg}")
    raise SystemExit(1)


def _ok(msg: str) -> None:
    print(f"[OK] {msg}")


def gate_knowledge_replay_deterministic() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        kl = KnowledgeLog(base_dir=tmp)

        # append 3 deterministic records
        kl.append(KnowledgeRecord(slot_id="S1", kind="ingest", ts=1, shard=0, meta={"h": "a"}))
        kl.append(KnowledgeRecord(slot_id="S2", kind="ingest", ts=2, shard=0, meta={"h": "b"}))
        kl.append(KnowledgeRecord(slot_id="S3", kind="ingest", ts=3, shard=1, meta={"h": "c"}))

        rows1 = list(kl.iter_records())

        # order + content checks
        if [r["slot_id"] for r in rows1] != ["S1", "S2", "S3"]:
            _fail("knowledge replay: order mismatch(slot_id)")
        if [r["ts"] for r in rows1] != [1, 2, 3]:
            _fail("knowledge replay: order mismatch(ts)")
        if rows1[0]["meta"].get("h") != "a":
            _fail("knowledge replay: meta mismatch")
        if rows1[2].get("shard") != 1:
            _fail("knowledge replay: shard mismatch")
        _ok("knowledge replay: deterministic order/content")

        # new instance replay must match exactly
        kl2 = KnowledgeLog(base_dir=tmp)
        rows2 = list(kl2.iter_records())
        if rows2 != rows1:
            _fail("knowledge replay: new instance mismatch")
        _ok("knowledge replay: new instance matches")


def main() -> None:
    gate_knowledge_replay_deterministic()
    print("[PASS] knowledge_replay_gate")


if __name__ == "__main__":
    main()
