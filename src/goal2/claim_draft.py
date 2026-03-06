from __future__ import annotations
from dataclasses import dataclass
from typing import Literal, Optional


@dataclass(frozen=True)
class ClaimDraft:
    claim_text: str
    source_id: str
    source_type: Literal["url", "rss", "pdf", "api", "text"]
    raw_bytes_hash: str
    segment_hash: str
    parser: str
    observed_bucket: int
    event_time: Optional[int]
    label: Literal["fact", "rumor", "uncertain"]
