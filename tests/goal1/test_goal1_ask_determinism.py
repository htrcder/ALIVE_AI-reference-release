from __future__ import annotations

from pathlib import Path

from src.goal1.safe_append import safe_append_line
from src.goal1.ask import ask


def test_goal1_ask_is_deterministic(tmp_path: Path) -> None:
    slots = tmp_path / "slots_goal1.log"
    turns = tmp_path / "turns_goal1.log"

    # 동일 state 구성
    safe_append_line(slots, "PUT\tk2\tv2")
    safe_append_line(slots, "PUT\tk1\tv1")
    safe_append_line(slots, "DEL\tk2")

    r1 = ask("what do you know?", slots_path=slots, turns_path=turns)
    r2 = ask("what do you know?", slots_path=slots, turns_path=turns)

    assert r1.answer_text == r2.answer_text
    assert r1.answer_hash == r2.answer_hash

    # turns에는 해시만 들어가야 하므로 원문 질문이 그대로 저장되면 안됨
    content = turns.read_text(encoding="utf-8")
    assert "what do you know?" not in content
    assert r1.answer_text not in content
