# src/goal2/from_exportv5.py
from __future__ import annotations

from typing import Any, Dict, List

from src.goal2.claim_schema import ClaimPayload


def claims_from_exportv5(exportv5: Dict[str, Any]) -> List[ClaimPayload]:
    """
    Deterministic, runtime-only transform.
    - Does NOT write SSOT.
    - Produces ClaimPayload candidates from strict-json ExportV5.

    Contract:
      - If no candidates, return [] (caller decides UNKNOWN).
      - Must be stable for identical exportv5.
    """
    out: List[ClaimPayload] = []

    # Expect translator produced nodes list (Phase8 minimal export).
    nodes = exportv5.get("nodes", [])
    if not isinstance(nodes, list):
        return out

    # For each node, generate a ClaimPayload candidate.
    # NOTE: no guessing extra fields. Use deterministic defaults.
    for i, n in enumerate(nodes):
        if not isinstance(n, dict):
            continue
        nid = n.get("id") or f"node{i}"
        text = n.get("text") or n.get("label") or str(nid)

        claim: ClaimPayload = {
            "id": str(nid),
            "text": str(text),
            "provenance": {
                "source_id": "exportv5",
                "source_type": "exportv5",
                "raw_bytes_hash": "00",
                "segment_hash": "00",
                "parser": "from_exportv5",
            },
            "time": {"observed_bucket": 0, "event_time": None},
            "label": "uncertain",
        }
        out.append(claim)

    return out
