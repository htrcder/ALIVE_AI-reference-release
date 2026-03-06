from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.goal1.constants import SLOTS_PATH, TURNS_PATH
from src.goal1.hashutil import sha256_hex
from src.goal1.replay import replay_slots
from src.goal1.turns import TurnHashes, append_turn_hashes


@dataclass(frozen=True)
class AskResult:
    answer_text: str
    answer_hash: str


def ask(question_text: str, *, slots_path: Path = SLOTS_PATH, turns_path: Path = TURNS_PATH) -> AskResult:
    """
    Goal1 ASK (V2 minimal)

    규칙:
    - 근거는 slots replay 결과(state)만 사용
    - LLM 금지
    - turns_goal1.log에는 IN/OUT 해시만 append
    - 출력은 결정론적이어야 함
    """
    state = replay_slots(slots_path)

    # 결정론적 출력: key 정렬 + 개수 요약
    keys = sorted(state.keys())
    preview = ", ".join(keys[:10])
    answer_text = f"KNOWN_KEYS({len(keys)}): {preview}"

    in_hash = sha256_hex(question_text)
    out_hash = sha256_hex(answer_text)

    append_turn_hashes(turns_path, TurnHashes(in_hash=in_hash, out_hash=out_hash))

    return AskResult(answer_text=answer_text, answer_hash=out_hash)
