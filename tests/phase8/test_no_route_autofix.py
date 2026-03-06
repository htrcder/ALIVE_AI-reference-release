import pytest
from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_no_route_target_autofix_makes_ok(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALIVE_AUTOFIX_NO_ROUTE", "1")

    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)

    # start routed to shard 7
    srl.append_split(1, 1, 7)

    # target (100,100) unrouted, but nearby is routed (within R=3)
    srl.append_split(99, 100, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (100,100)", cfg=cfg)

    assert ans.startswith("OK:")
    assert "target_fix=(99,100)" in ans


def test_no_route_both_stays_unknown_if_no_nearby_routes(tmp_path: Path) -> None:
    log = tmp_path / "split_rules.log"
    SplitRulesLog(log)  # empty routing

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (2,2)", cfg=cfg)

    assert ans.startswith("UNKNOWN:")
    assert "cause=NO_ROUTE_BOTH" in ans
