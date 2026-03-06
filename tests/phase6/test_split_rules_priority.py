from __future__ import annotations

import json
import zlib
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog


def _mk_split_line(x: int, y: int, to: int) -> str:
    rec_no_crc = {"t": "SPLIT", "x": x, "y": y, "to": to}
    canonical = json.dumps(rec_no_crc, sort_keys=True, separators=(",", ":")).encode()
    crc = zlib.crc32(canonical) & 0xFFFFFFFF
    rec = dict(rec_no_crc)
    rec["crc"] = crc
    return json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n"


def test_split_rules_priority_root_only(tmp_path, monkeypatch):
    """
    split_rules.log가 SSOT.
    - root split_rules.log 없을 때: registry/cache shadow가 있어도 영향을 받으면 안 됨
    - root split_rules.log 있으면: root 내용이 라우팅을 결정해야 함
    """
    work = tmp_path
    monkeypatch.chdir(work)

    # shadow (읽히면 안 됨)
    (work / "registry").mkdir()
    (work / "cache").mkdir()
    (work / "registry" / "split_rules.log").write_text(_mk_split_line(1, 2, 9), encoding="utf-8")
    (work / "cache" / "split_rules.log").write_text(_mk_split_line(1, 2, 9), encoding="utf-8")

    root_log = work / "split_rules.log"

    # 1) root log 없으면: shadow가 있어도 shard는 기본(0)이어야 함
    idx0 = SplitRulesLog(root_log).replay()
    assert idx0.get_shard(1, 2) == 0

    # 2) root log 만들면: root 값이 적용돼야 함
    root_log.write_text(_mk_split_line(1, 2, 7), encoding="utf-8")
    idx1 = SplitRulesLog(root_log).replay()
    assert idx1.get_shard(1, 2) == 7
