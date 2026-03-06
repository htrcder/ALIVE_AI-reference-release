from __future__ import annotations
from typing import List

from src.goal2.claim_schema import ClaimPayload
from src.goal2.commit.commit_plan import CommitPlan
from src.goal2.commit.write_validator import validate_goal2_write
from src.goal2.claim_schema import validate_claim_payload_size


def build_commit_plan_dry_run(payloads: List[ClaimPayload]) -> CommitPlan:
    # 모든 payload는 “SSOT write 직전 조건”을 만족해야 plan에 들어갈 수 있다.
    for p in payloads:
        validate_goal2_write(p)
        validate_claim_payload_size(p)
    return CommitPlan(mode="dry_run", payloads=payloads)
