from pathlib import Path

from src.phase2.split_rules import SplitRulesLog
from tools.auto_cover_from_questions import main as auto_cover_main


def test_auto_cover_unifies_connected_components(tmp_path: Path) -> None:
    q = tmp_path / "questions.txt"
    # (1,1)-(2,2) 연결, (2,2)-(3,3) 연결 => 3개 모두 같은 shard
    q.write_text(
        "\n".join(
            [
                "path? (1,1) -> (2,2)",
                "path? (2,2) -> (3,3)",
            ]
        ),
        encoding="utf-8",
    )

    out = tmp_path / "auto_split_rules.log"

    # run tool
    auto_cover_main(["--questions", str(q), "--out", str(out), "--shard-base", "100"])

    idx = SplitRulesLog(out).replay()
    s1 = idx.get_shard(1, 1)
    s2 = idx.get_shard(2, 2)
    s3 = idx.get_shard(3, 3)

    assert s1 == 100
    assert s2 == 100
    assert s3 == 100
