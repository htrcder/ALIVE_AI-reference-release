# src/goal2/engine/v4_minimal_claimize.py
from __future__ import annotations
from typing import Dict, List


def claimize_v1(sentences: List[str]) -> List[Dict]:
    """
    Step3-B minimal claimizer:
    - deterministic
    - returns list of dict claims
    Schema (minimal):
    {"claim_id": "...", "s": "...", "p": "...", "o": "..."}
    For now: empty (we only gate the plumbing first).
    """
    _ = sentences
    return []
