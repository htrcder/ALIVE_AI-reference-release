from __future__ import annotations

from .v4_policy_loader import load_policies


def apply_global_recognition_v1(claims: list[dict]) -> list[dict]:
    """
    Step3-J: policy hook only.
    If algo is DISABLED_FOR_STEP2 -> no-op.
    """
    policies = load_policies()
    algo = str(policies["global_recognition_algo_v1"].get("algo", "")).strip()

    if algo == "DISABLED_FOR_STEP2":
        return claims

    # Future: implement real algo variants here.
    # For now: still deterministic no-op fallback.
    return claims
