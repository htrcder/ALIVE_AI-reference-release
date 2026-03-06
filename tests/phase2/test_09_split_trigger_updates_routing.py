# tests/phase2/test_09_split_trigger_updates_routing.py
from pathlib import Path

import pytest

from src.phase2.shard_engine import ShardEngine
from src.phase2.depth_trigger import DEPTH_LIMIT
from src.phase2.lane import MAX_LANES


def test_split_trigger_writes_rule_and_routes_to_new_shard(tmp_path: Path):
    log = tmp_path / "split_rules.log"
    eng = ShardEngine(split_log_path=log, width=1, height=1)

    x, y = 0, 0

    # 800번까지는 shard0에 저장됨 (16 lanes * 50 depth)
    for i in range(MAX_LANES * DEPTH_LIMIT):
        sid, _ = eng.put(x, y, head_slot_id=100000 + i)
        assert sid == 0

    # 801번째는 split 발생 -> shard1로 저장되고 라우팅도 전환되어야 함
    sid2, _ = eng.put(x, y, head_slot_id=999999)
    assert sid2 == 1

    # 이후 put도 shard1로 가야 함(라우팅 전환 확인)
    sid3, _ = eng.put(x, y, head_slot_id=999998)
    assert sid3 == 1

    # 재시작(replay) 후에도 shard1 라우팅 유지
    eng2 = ShardEngine(split_log_path=log, width=1, height=1)
    assert eng2.route(x, y) == 1
    sid4, _ = eng2.put(x, y, head_slot_id=777777)
    assert sid4 == 1
