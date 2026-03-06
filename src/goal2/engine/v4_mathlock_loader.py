from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def load_bindings() -> dict:
    p = ROOT / "bindings" / "goal2_product_bindings_v1.json"
    return json.loads(p.read_text(encoding="utf-8"))


def mathlock_spec_path() -> Path:
    b = load_bindings()
    rel = b["MATHLOCK"]["spec_path"]
    p = (ROOT / rel).resolve()
    if not p.exists():
        raise FileNotFoundError(str(p))
    return p


def read_mathlock_text() -> str:
    return mathlock_spec_path().read_text(encoding="utf-8")
