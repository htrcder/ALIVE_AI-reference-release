from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4


def test_ok_contains_explain_field(tmp_path: Path) -> None:
    log = tmp_path / "split_rules.log"
    srl = SplitRulesLog(log)
    srl.append_split(1, 1, 7)
    srl.append_split(2, 2, 7)

    cfg = RealReasonerConfig(split_rules_log=log)
    ans = answer_with_phase4("path? (1,1) -> (2,2)", cfg=cfg)

    assert ";explain=" in ans
    assert "QC verified" in ans
