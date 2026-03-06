from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load_bindings() -> dict:
    p = ROOT / "bindings" / "goal2_product_bindings_v1.json"
    return json.loads(p.read_text(encoding="utf-8"))


def load_policies() -> dict:
    b = load_bindings()
    req = b["REQUIRED"]
    return {
        "epistemic_scoring_v1": req["epistemic_scoring_v1"],
        "recheck_intervals_v1": req["recheck_intervals_v1"],
        "budget_policy_v1": req["budget_policy_v1"],
        "source_reliability_table_v1": req["source_reliability_table_v1"],
        "global_recognition_algo_v1": req["global_recognition_algo_v1"],
    }
