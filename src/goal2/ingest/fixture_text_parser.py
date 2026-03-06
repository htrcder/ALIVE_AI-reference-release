from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import List


@dataclass(frozen=True)
class FixtureParseResult:
    raw_bytes_hash: str
    segments: List[str]


def parse_fixture_text_bytes(*, b: bytes) -> FixtureParseResult:
    """
    Deterministic fixture parser (NO web):
    - decode: utf-8 with strict replacement to avoid platform variance
    - segments: non-empty stripped lines
    - order preserved
    """
    raw_hash = sha256(b).hexdigest()

    # NOTE: errors="replace" makes decoding deterministic across odd bytes
    text = b.decode("utf-8", errors="replace")

    segs: List[str] = []
    for line in text.splitlines():
        t = line.strip()
        if t:
            segs.append(t)

    return FixtureParseResult(raw_bytes_hash=raw_hash, segments=segs)