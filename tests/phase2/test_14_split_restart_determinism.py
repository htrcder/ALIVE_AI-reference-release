from pathlib import Path

from src.phase2.split_rules import SplitRulesLog


def test_split_restart_determinism(tmp_path: Path):
    log_path = tmp_path / "split_rules.log"

    # 1️⃣ split 기록
    log1 = SplitRulesLog(log_path)
    log1.append_split(1, 2, 5)
    log1.append_split(3, 4, 7)

    # 2️⃣ 재시작 시뮬레이션 (새 인스턴스)
    log2 = SplitRulesLog(log_path)
    idx = log2.replay()

    # 3️⃣ 동일 routing 보장
    assert idx.get_shard(1, 2) == 5
    assert idx.get_shard(3, 4) == 7
