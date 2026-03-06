from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Tuple

from src.runtime.llm_client import AbortError
from src.runtime.v41_truth import TruthChannel


_CIT_TAG_RE = re.compile(r"\[\[CIT:([A-Za-z0-9_\-:.]+)\]\]")
_CITHASH_RE = re.compile(r"<!--alive:cithash=([a-f0-9]{64})-->")

# v4.1: “사실 단정 라인”은 의미기반이 아니라 문자열 기반으로 고정
# - 라인 시작이 "FACT:" 이면, 그 라인에는 [[CIT:...]] 가 반드시 포함되어야 한다.
_ASSERT_PREFIX = "FACT:"


@dataclass(frozen=True)
class RenderResult:
    truth: TruthChannel
    rendered_text: str


def validate_citation_boundary(expr_text: str) -> Tuple[bool, str]:
    """
    Gate A:
    1) [[CIT:...]] 태그가 1개도 없으면 FAIL
    2) FACT: 라인에 [[CIT:...]] 없으면 FAIL
    """
    if not _CIT_TAG_RE.search(expr_text or ""):
        return False, "NO_CIT_TAG"

    for line in (expr_text or "").splitlines():
        if line.startswith(_ASSERT_PREFIX):
            if not _CIT_TAG_RE.search(line):
                return False, "ASSERT_WITHOUT_CIT"

    return True, "OK"


def render_with_cithash(*, truth: TruthChannel, expr_text: str) -> RenderResult:
    """
    Renderer:
    - Expression은 비결정론 가능 (LLM)
    - Truth는 결정론 비교 대상
    - cithash는 Truth로만 계산 (LLM 비의존)
    - Boundary 위반 시 Truth를 UNKNOWN으로 강등 (결정론 사유 코드 고정)
    """
    ok, reason = validate_citation_boundary(expr_text)

    if not ok:
        truth2 = TruthChannel(
            verdict="UNKNOWN",
            reason=reason,
            cited_claim_ids=list(truth.cited_claim_ids),
            confidence=0.0,
        )
        rendered = f"UNKNOWN\n<!--alive:cithash={truth2.cithash_hex()}-->"
        return RenderResult(truth=truth2, rendered_text=rendered)

    rendered = f"{expr_text.rstrip()}\n<!--alive:cithash={truth.cithash_hex()}-->"
    return RenderResult(truth=truth, rendered_text=rendered)


def verify_cithash(*, truth: TruthChannel, rendered_text: str) -> None:
    """
    Gate B:
    - rendered_text에 붙은 cithash가 Truth의 cithash와 다르면 Abort
    """
    m = _CITHASH_RE.search(rendered_text or "")
    if not m:
        raise AbortError("CIT_HASH_MISSING")

    got = m.group(1)
    exp = truth.cithash_hex()
    if got != exp:
        raise AbortError("CIT_HASH_MISMATCH")