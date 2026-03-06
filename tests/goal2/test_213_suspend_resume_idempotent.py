from __future__ import annotations

from src.goal2.engine.goal2_entry import Goal2EngineConfig, select_claim
from src.goal2.engine.suspend_resume import (
    resume_to_completion,
    run_until_suspend_or_done,
)
from src.goal2.claim_schema import ClaimPayload


def _mk_claim(i: int) -> ClaimPayload:
    # ClaimPayload schema 충족(결정론 고정값만 사용)
    return {
        "id": f"c{i:02d}",
        "text": f"claim {i}",
        "provenance": {
            "source_id": "fixture:g9",
            "source_type": "text",
            "raw_bytes_hash": "00" * 32,
            "segment_hash": f"{i:02d}" * 32,
            "parser": "fixture_g9_v1",
        },
        "time": {"observed_bucket": 123, "event_time": None},
        "label": "uncertain",
    }


def test_g9_suspend_resume_idempotent_engine_result_same() -> None:
    claims = [_mk_claim(i) for i in range(10)]
    cfg = Goal2EngineConfig(use_mathlock=False)
    as_of = 1700000000

    # baseline: budget 없이 한 번에 실행
    baseline = select_claim(claims, as_of_unix=as_of, cfg=cfg)

    # budget을 작게 해서 강제로 suspend 발생
    budget = 3
    done, suspended = run_until_suspend_or_done(
        claims,
        as_of_unix=as_of,
        cfg=cfg,
        budget=budget,
        token=None,
    )
    assert done is None
    assert suspended is not None
    assert suspended.token.next_index == 3

    # resume 전체 완료 결과는 baseline과 같아야 한다
    resumed = resume_to_completion(
        claims,
        as_of_unix=as_of,
        cfg=cfg,
        budget=budget,
    )
    assert resumed == baseline

    # idempotent: 동일 입력으로 다시 돌려도 동일
    resumed2 = resume_to_completion(
        claims,
        as_of_unix=as_of,
        cfg=cfg,
        budget=budget,
    )
    assert resumed2 == baseline