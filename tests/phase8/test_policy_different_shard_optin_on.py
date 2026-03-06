import pytest
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_different_shard_optin_can_fix(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALIVE_AUTOFIX_DIFFERENT_SHARD", "1")

    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)

    # start shard 7
    srl.append_split(1, 1, 7)

    # target shard 8, but nearby can route to shard 7 (enables fix within small R)
    srl.append_split(100, 100, 8)
    srl.append_split(99, 100, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (100,100)", cfg=cfg)

    assert ans.startswith("OK:")
    assert "target_fix=(99,100)" in ans
