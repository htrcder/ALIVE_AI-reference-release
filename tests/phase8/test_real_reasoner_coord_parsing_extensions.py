from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from src.phase8.real_reasoner import RealReasonerConfig, parse_two_coords, answer_with_phase4


def test_parse_two_coords_supports_brackets_and_plain_pairs() -> None:
    assert parse_two_coords("[1,2] to [3,4]") == ((1, 2), (3, 4))
    assert parse_two_coords("1,2 -> 3,4") == ((1, 2), (3, 4))


def test_answer_with_phase4_accepts_bracket_coords(tmp_path: Path) -> None:
    # 최소 split_rules.log: 존재만
    log = tmp_path / "split_rules.log"
    SplitRulesLog(log)
    cfg = RealReasonerConfig(split_rules_log=log)

    # 동일 좌표 2개면 QC same-node로 OK가 가능해야 한다.
    ans = answer_with_phase4("check [1,1] -> [1,1]", cfg=cfg)
    assert ans.startswith("OK:") or ans.startswith("UNKNOWN:")
