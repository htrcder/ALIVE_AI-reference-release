from __future__ import annotations

from .v4_policy_loader import load_policies

from .v4_global_recognition import apply_global_recognition_v1

from .v4_mathlock_hash import norm_v1, claim_id_v1


def claimize_v1(text: str) -> list[dict]:
    policies = load_policies()
    recheck_days = int(policies["recheck_intervals_v1"]["default_days"])
    rel = policies["source_reliability_table_v1"]
    default_conf = float(rel.get("C", 0.5))
    conf = float(rel.get("A", default_conf))

    limit = int(policies["budget_policy_v1"]["max_node_scan_per_query"])

    lines = [l.strip() for l in (text or "").split("\n") if l.strip()]
    lines = lines[:limit]

    out: list[dict] = []
    for l in lines:
        norm = norm_v1(l)
        out.append({
            "id": claim_id_v1(norm),
            "text": norm,
            "confidence": conf,
            "recheck_days": recheck_days,
        })
    return apply_global_recognition_v1(out)


