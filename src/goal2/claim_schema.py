# src/goal2/claim_schema.py

from __future__ import annotations
from typing import TypedDict, Literal, Optional, Dict, Any
import json


MAX_CLAIM_BYTES = 4096
MAX_PROVENANCE_BYTES = 1024


class Provenance(TypedDict):
    source_id: str
    source_type: Literal["url", "rss", "pdf", "api", "text"]
    raw_bytes_hash: str
    segment_hash: str
    parser: str


class TimeInfo(TypedDict):
    observed_bucket: int
    event_time: Optional[int]


class ClaimPayload(TypedDict):
    id: str
    text: str
    provenance: Provenance
    time: TimeInfo
    label: Literal["fact", "rumor", "uncertain"]


def _byte_size(obj: Dict[str, Any]) -> int:
    return len(json.dumps(obj, ensure_ascii=False).encode("utf-8"))


def validate_claim_payload_size(payload: ClaimPayload) -> None:
    total_size = _byte_size(payload)
    if total_size > MAX_CLAIM_BYTES:
        raise ValueError(f"Claim exceeds MAX_CLAIM_BYTES: {total_size}")

    prov_size = _byte_size(payload["provenance"])
    if prov_size > MAX_PROVENANCE_BYTES:
        raise ValueError(f"Provenance exceeds MAX_PROVENANCE_BYTES: {prov_size}")
