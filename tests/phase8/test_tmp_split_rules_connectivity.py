from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_connected_nodes_in_same_shard_returns_ok(tmp_path: Path) -> None:
    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)

    # route both nodes to same shard
    srl.append_split(1, 1, 7)
    srl.append_split(2, 2, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (2,2)", cfg=cfg)

    assert ans.startswith("OK:")
