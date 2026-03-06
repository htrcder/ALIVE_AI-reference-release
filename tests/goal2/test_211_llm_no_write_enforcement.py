from __future__ import annotations

from pathlib import Path

import pytest

from src.goal1.goal1_paths import Goal1Paths
from src.goal2.commit.real_commit import commit_payloads_via_goal1_zbin_slots
from src.goal2.commit.write_validator import AbortError


def test_g11_llm_no_write_enforcement_blocks_and_no_ssot_change(tmp_path: Path) -> None:
    base = tmp_path
    paths = Goal1Paths(base)

    # SSOT 파일은 존재할 수 있으나, "변화(append)"는 없어야 한다.
    paths.zbin_path.parent.mkdir(parents=True, exist_ok=True)
    paths.zbin_path.touch(exist_ok=True)
    paths.slots_path.touch(exist_ok=True)

    z0 = paths.zbin_path.stat().st_size
    s0 = paths.slots_path.stat().st_size

    # LLM/대화 계층에서 올 수 있는 "나쁜 payload" 시뮬레이션
    # - 키에 prompt/question/body/content/html 등 substring이 섞이면 반드시 Abort
    bad_payload = {
        "id": "x",
        "text": "ok-text",
        "prompt": "this must never be stored",  # banned substring (G11)
    }

    with pytest.raises(AbortError):
        commit_payloads_via_goal1_zbin_slots(goal1_base_dir=base, payloads=[bad_payload])  # type: ignore[arg-type]

    # append-only + no-write 보장: 파일 사이즈가 증가하면 안 됨
    z1 = paths.zbin_path.stat().st_size
    s1 = paths.slots_path.stat().st_size
    assert z1 == z0
    assert s1 == s0