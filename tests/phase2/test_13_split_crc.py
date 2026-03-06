from pathlib import Path
import pytest

from src.phase2.split_rules import SplitRulesLog


def test_split_rules_crc_detects_corruption(tmp_path: Path):
    log = tmp_path / "split_rules.log"
    s = SplitRulesLog(log)

    s.append_split(0, 0, 1)

    data = bytearray(log.read_bytes())
    data[-2] ^= 0x01  # 손상
    log.write_bytes(data)

    with pytest.raises(RuntimeError):
        s.replay()
