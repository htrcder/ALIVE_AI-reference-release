from __future__ import annotations

import hashlib


def norm_v1(s: str) -> str:
    # Step3-C: minimal deterministic normalization (placeholder for MathLock wiring)
    # - strip
    # - collapse internal whitespace to single space
    t = (s or "").strip()
    return " ".join(t.split())


def hash_v1(norm_text: str) -> str:
    b = (norm_text or "").encode("utf-8")
    return hashlib.sha256(b).hexdigest()


def claim_id_v1(claim_key: str) -> str:
    # claim_key must already be canonical string
    return hash_v1(norm_v1(claim_key))
