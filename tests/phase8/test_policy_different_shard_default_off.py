from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_different_shard_is_unknown_by_default(tmp_path: Path) -> None:
    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)

    # start shard 7, target shard 8
    srl.append_split(1, 1, 7)
    srl.append_split(100, 100, 8)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (100,100)", cfg=cfg)

    assert ans.startswith("UNKNOWN:")
    assert "cause=DIFFERENT_SHARD" in ans
