from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_ok_contains_meta_detail(tmp_path: Path) -> None:
    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)
    srl.append_split(1, 1, 7)
    srl.append_split(2, 2, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (2,2)", cfg=cfg)

    assert ans.startswith("OK:verified:")
    assert "start=(1,1)" in ans
    assert "target=(2,2)" in ans
    assert "shard_s=7" in ans
    assert "shard_t=7" in ans
