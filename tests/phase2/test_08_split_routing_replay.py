from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase2.shard_router import ShardRouter


def test_split_routing_and_replay(tmp_path: Path):
    log = tmp_path / "split_rules.log"

    s = SplitRulesLog(log)

    # 기본 shard는 0
    idx = s.replay()
    router = ShardRouter(idx)
    assert router.route(0, 0) == 0

    # split 발생 -> shard1
    s.append_split(0, 0, 1)

    # 재시작(replay)
    idx2 = s.replay()
    router2 = ShardRouter(idx2)

    assert router2.route(0, 0) == 1
    assert router2.route(1, 1) == 0  # 다른 좌표는 여전히 shard0
