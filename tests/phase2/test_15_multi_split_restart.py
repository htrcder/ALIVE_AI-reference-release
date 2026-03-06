from pathlib import Path
from src.phase2.split_rules import SplitRulesLog


def test_multi_split_restart_determinism(tmp_path: Path):
    log_path = tmp_path / "split_rules.log"

    # 1️⃣ 여러 split 기록 (순서 섞음)
    log1 = SplitRulesLog(log_path)
    log1.append_split(5, 5, 2)
    log1.append_split(1, 1, 3)
    log1.append_split(5, 5, 4)  # overwrite
    log1.append_split(9, 9, 8)

    # 2️⃣ 재시작
    log2 = SplitRulesLog(log_path)
    idx = log2.replay()

    # 3️⃣ 마지막 split 값이 유지되어야 함
    assert idx.get_shard(5, 5) == 4
    assert idx.get_shard(1, 1) == 3
    assert idx.get_shard(9, 9) == 8
