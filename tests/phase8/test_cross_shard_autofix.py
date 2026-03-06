import pytest
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_cross_shard_autofix_adjusts_target_to_start_shard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # opt-in: DIFFERENT_SHARD auto-fix is OFF by default
    monkeypatch.setenv("ALIVE_AUTOFIX_DIFFERENT_SHARD", "1")

    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)

    # start is shard 7
    srl.append_split(1, 1, 7)

    # original target is shard 8
    srl.append_split(100, 100, 8)

    # but a nearby coordinate of target is shard 7 (within R=2)
    srl.append_split(99, 100, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (100,100)", cfg=cfg)

    assert ans.startswith("OK:")
    assert "target_fix=(99,100)" in ans
