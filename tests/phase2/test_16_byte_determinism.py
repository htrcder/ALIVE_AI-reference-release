from pathlib import Path
from src.phase2.split_rules import SplitRulesLog


def write_sequence(path: Path):
    s = SplitRulesLog(path)
    s.append_split(1, 1, 2)
    s.append_split(2, 2, 3)
    s.append_split(3, 3, 4)


def test_split_log_byte_determinism(tmp_path: Path):
    log1 = tmp_path / "a.log"
    log2 = tmp_path / "b.log"

    write_sequence(log1)
    write_sequence(log2)

    assert log1.read_bytes() == log2.read_bytes()
