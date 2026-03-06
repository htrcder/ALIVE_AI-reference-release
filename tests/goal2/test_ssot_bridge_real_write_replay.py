from __future__ import annotations

from pathlib import Path

from goal2.engine.v4_ssot_bridge import ssot_append_goal2
from goal1.goal1_paths import Goal1Paths
from goal1.zbin_store import ZBinStore
from phase2.replay_index import SlotsLogReplay


def test_ssot_bridge_real_write_replay(tmp_path: Path) -> None:
    base = tmp_path

    claims = [
        {"id": "c1", "text": "alpha", "confidence": 0.7, "recheck_days": 30},
        {"id": "c2", "text": "beta", "confidence": 0.7, "recheck_days": 30},
    ]

    n = ssot_append_goal2(base, claims)
    assert n == 2

    paths = Goal1Paths(base)

    # replay 결과에 slot->off가 잡혀야 한다 (PUT만 인식)
    idx = SlotsLogReplay(paths.slots_path).replay()
    assert len(idx.slot_to_offset) >= 2

    # 실제로 zbin에서 payload가 읽혀야 한다
    zbin = ZBinStore(paths.zbin_path)

    # 새로 들어간 마지막 2개 slot을 찾아 검증
    # (slot 번호는 기존 데이터가 있을 수도 있으니 "끝에서 2개"를 검사)
    last_slots = sorted(idx.slot_to_offset.keys())[-2:]
    for s in last_slots:
        off = idx.slot_to_offset[s]
        obj = zbin.read_obj_at_offset(off)
        assert obj is not None
        assert obj.get("kind") == "G2_CLAIM_V1"
        assert obj.get("slot") == s
        assert "claim" in obj
        assert "id" in obj["claim"]
