from __future__ import annotations
from hashlib import sha256
from typing import Iterable, List, Optional

from src.goal2.claim_draft import ClaimDraft


def _sha256_hex(s: str) -> str:
    return sha256(s.encode("utf-8")).hexdigest()


def segments_to_claimdrafts(
    *,
    segments: Iterable[str],
    source_id: str,
    source_type: str,
    parser: str,
    raw_bytes_hash: str,
    observed_bucket: int,
    event_time: Optional[int] = None,
    default_label: str = "uncertain",
) -> List[ClaimDraft]:
    """
    Deterministic conversion:
    - Input order preserved
    - segment_hash = sha256(segment_text)
    - claim_text = segment_text (no summarization here)
    - size/banned checks happen later (write_validator + size caps)
    """
    out: List[ClaimDraft] = []
    for seg in segments:
        seg_text = "" if seg is None else str(seg)
        seg_hash = _sha256_hex(seg_text)
        out.append(
            ClaimDraft(
                claim_text=seg_text,
                source_id=source_id,
                source_type=source_type,  # type: ignore[arg-type]
                raw_bytes_hash=raw_bytes_hash,
                segment_hash=seg_hash,
                parser=parser,
                observed_bucket=observed_bucket,
                event_time=event_time,
                label=default_label,  # type: ignore[arg-type]
            )
        )
    return out
