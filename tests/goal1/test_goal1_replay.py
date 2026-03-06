from __future__ import annotations

from pathlib import Path

from src.goal1.safe_append import safe_append_line
from src.goal1.replay import replay_slots


def test_goal1_replay_basic(tmp_path: Path) -> None:
    p = tmp_path / "slots_goal1.log"

    safe_append_line(p, "PUT\tk1\tv1")
    safe_append_line(p, "PUT\tk2\tv2")
    safe_append_line(p, "DEL\tk1")

    state = replay_slots(p)

    assert state == {"k2": "v2"}


def test_goal1_replay_partial_tail(tmp_path: Path) -> None:
    p = tmp_path / "slots_goal1.log"

    # 정상 라인
    safe_append_line(p, "PUT\tk1\tv1")

    # 고의로 tail 잘림 시뮬레이션
    with p.open("ab") as f:
        f.write(b"PUT\tk2")  # 잘린 라인

    state = replay_slots(p)

    # 잘린 라인은 무시되어야 함
    assert state == {"k1": "v1"}
