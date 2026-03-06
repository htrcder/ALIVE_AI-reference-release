from __future__ import annotations
from dataclasses import dataclass
from typing import List, Literal

from src.goal2.claim_schema import ClaimPayload


@dataclass(frozen=True)
class CommitPlan:
    mode: Literal["dry_run"]  # 지금은 dry_run만 허용
    payloads: List[ClaimPayload]
    # 추후: resume_marker / budget_state 추가 가능 (지금은 금지)
