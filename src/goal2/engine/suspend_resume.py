from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from src.goal2.claim_schema import ClaimPayload
from src.goal2.engine.goal2_entry import Goal2EngineConfig, select_claim
from src.goal2.engine.types import EngineResult


@dataclass(frozen=True)
class ResumeToken:
    """
    Deterministic resume token (runtime-only):
    - next_index: 다음에 처리할 claim index
    - budget: 1회 실행에서 처리 가능한 claim 개수(고정)
    """
    next_index: int
    budget: int


@dataclass(frozen=True)
class SuspendResult:
    """
    suspend 되었을 때의 결과:
    - partial_claims: 지금까지 누적된 claim들(순서 보존)
    - token: resume 정보
    """
    partial_claims: Tuple[ClaimPayload, ...]
    token: ResumeToken


def run_until_suspend_or_done(
    claims: List[ClaimPayload],
    *,
    as_of_unix: int,
    cfg: Goal2EngineConfig,
    budget: int,
    token: Optional[ResumeToken] = None,
) -> Tuple[Optional[EngineResult], Optional[SuspendResult]]:
    """
    budget 초과 시 suspend(=중단)하고 resume token을 반환한다.
    - SSOT write 금지
    - 동일 입력/동일 token -> 동일 출력

    반환:
      - (EngineResult, None) : 완료
      - (None, SuspendResult): suspend
    """
    if budget <= 0:
        raise ValueError("budget must be >= 1")

    start = token.next_index if token is not None else 0
    if start < 0 or start > len(claims):
        raise ValueError("invalid resume token")

    end = min(start + budget, len(claims))
    partial = tuple(claims[:end])

    # 아직 남았으면 suspend
    if end < len(claims):
        return None, SuspendResult(
            partial_claims=partial,
            token=ResumeToken(next_index=end, budget=budget),
        )

    # 다 모였으면 엔진 평가(기존 엔진 사용 → silent change 없음)
    result = select_claim(list(partial), as_of_unix=as_of_unix, cfg=cfg)
    return result, None


def resume_to_completion(
    claims: List[ClaimPayload],
    *,
    as_of_unix: int,
    cfg: Goal2EngineConfig,
    budget: int,
) -> EngineResult:
    """
    budget을 일부러 작게 줘서 여러 번 suspend/resume를 발생시키더라도,
    최종 EngineResult는 직접 실행과 동일해야 한다.
    """
    token: Optional[ResumeToken] = None
    while True:
        done, suspended = run_until_suspend_or_done(
            claims,
            as_of_unix=as_of_unix,
            cfg=cfg,
            budget=budget,
            token=token,
        )
        if done is not None:
            return done
        assert suspended is not None
        token = suspended.token