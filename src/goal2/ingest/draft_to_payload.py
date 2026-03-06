from __future__ import annotations
from typing import List

from src.goal2.claim_draft import ClaimDraft
from src.goal2.claim_id import ClaimIdInputs, make_claim_id
from src.goal2.claim_schema import ClaimPayload, validate_claim_payload_size
from src.goal2.commit.write_validator import validate_goal2_write


def draft_to_payload(d: ClaimDraft) -> ClaimPayload:
    cid = make_claim_id(
        ClaimIdInputs(
            raw_bytes_hash=d.raw_bytes_hash,
            segment_hash=d.segment_hash,
            parser=d.parser,
            source_id=d.source_id,
            claim_text=d.claim_text,
        )
    )

    payload: ClaimPayload = {
        "id": cid,
        "text": d.claim_text,
        "provenance": {
            "source_id": d.source_id,
            "source_type": d.source_type,
            "raw_bytes_hash": d.raw_bytes_hash,
            "segment_hash": d.segment_hash,
            "parser": d.parser,
        },
        "time": {
            "observed_bucket": d.observed_bucket,
            "event_time": d.event_time,
        },
        "label": d.label,
    }

    # Hard gates before any SSOT write attempt:
    validate_goal2_write(payload)          # forbidden/banned key block
    validate_claim_payload_size(payload)   # size caps
    return payload


def drafts_to_payloads(drafts: List[ClaimDraft]) -> List[ClaimPayload]:
    return [draft_to_payload(d) for d in drafts]
