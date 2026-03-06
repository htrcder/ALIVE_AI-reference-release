# src/router.py
from __future__ import annotations

from src.config import TARGET_CATEGORY_RULE
from src.phase1.router_rules import route_category

def route(question: str) -> str:
    # Phase1: router_ssot_v1만 허용
    if TARGET_CATEGORY_RULE != "router_ssot_v1":
        raise RuntimeError(f"Unsupported TARGET_CATEGORY_RULE={TARGET_CATEGORY_RULE}")
    return route_category(question)
