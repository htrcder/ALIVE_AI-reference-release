# src/goal2/commit/write_validator.py
from __future__ import annotations

from typing import Any, Dict, Set


class AbortError(RuntimeError):
    """Hard abort for SSOT write violations."""
    pass


# 절대 금지(문서가 명시한 raw/blob 계열)
FORBIDDEN_TOP_KEYS: Set[str] = {
    "raw_html",
    "full_text_body",
    "external_document_blob",
    "unparsed_content",
}

# “외부 원문/질문/프롬프트/본문” 계열 금지 substring
# 단, ClaimPayload의 합법 키(text 등)는 allowlist로 예외 처리한다.
BANNED_KEY_SUBSTRINGS = (
    "question",
    "raw",
    "snippet",
    "html",
    "body",
    "content",
    "evidence",
    "transcript",
    "prompt",
)

# ClaimPayload 스키마에서 합법인 “정확한 키 이름” allowlist
# (스펙의 minimal locked schema 기준) 
ALLOWED_KEYS: Set[str] = {
    # ClaimPayload
    "id",
    "text",
    "provenance",
    "time",
    "label",
    # provenance
    "source_id",
    "source_type",
    "raw_bytes_hash",
    "segment_hash",
    "parser",
    # time
    "observed_bucket",
    "event_time",
}


def _walk(obj: Any) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            ks = str(k)
            lk = ks.lower()

            # 1) raw/blob 계열은 키 이름이 정확히 일치하면 즉시 Abort
            if ks in FORBIDDEN_TOP_KEYS:
                raise AbortError(f"forbidden key: {ks}")

            # 2) allowlist에 없는 키에 한해 금지 substring 검사
            #    (ClaimPayload의 'text' 같은 합법 키는 여기서 제외)
            if ks not in ALLOWED_KEYS:
                for sub in BANNED_KEY_SUBSTRINGS:
                    if sub in lk:
                        raise AbortError(f"banned key substring: {ks}")

            _walk(v)

    elif isinstance(obj, list):
        for it in obj:
            _walk(it)

    else:
        return


def validate_goal2_write(claim_payload: Dict[str, Any]) -> None:
    """
    Hard Gate before any SSOT append.
    - Pass: return None
    - Fail: raise AbortError (write MUST NOT proceed)
    """
    _walk(claim_payload)
