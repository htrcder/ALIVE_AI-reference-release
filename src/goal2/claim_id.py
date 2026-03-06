# src/goal2/claim_id.py

from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from typing import Optional

# Goal1 canonicalize 규칙에 바인딩되어야 한다.
# Goal1에 canonicalize 함수가 이미 있다면 그걸 import해서 써라.
# (경로가 다르면 ImportError 날 수 있으니, 우선 fallback은 금지하고 에러로 터뜨린다.)
try:
    from src.phase1.alias import canonicalize  # type: ignore
except Exception as e:  # pragma: no cover
    raise RuntimeError(
        "Goal2 claim_id must bind to Goal1 canonicalize (src.phase1.alias.canonicalize)."
    ) from e


@dataclass(frozen=True)
class ClaimIdInputs:
    raw_bytes_hash: str
    segment_hash: str
    parser: str
    source_id: str
    claim_text: str
    normalization_id: str = "NORM-V1"  # label only; canonicalize is the SSOT behavior


def _h(x: str) -> str:
    return sha256(x.encode("utf-8")).hexdigest()


def make_claim_id(inp: ClaimIdInputs) -> str:
    """
    Deterministic Claim ID rule (minimal):
    id = sha256(
        raw_bytes_hash + "|" +
        segment_hash + "|" +
        parser + "|" +
        source_id + "|" +
        normalization_id + "|" +
        canonicalize(claim_text)
    )
    """
    canon = canonicalize(inp.claim_text)
    material = (
        f"{inp.raw_bytes_hash}|{inp.segment_hash}|{inp.parser}|{inp.source_id}|"
        f"{inp.normalization_id}|{canon}"
    )
    return _h(material)
