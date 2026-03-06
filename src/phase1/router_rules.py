# src/phase1/router_rules.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple

from src.phase1.alias import canonicalize

@dataclass(frozen=True)
class Rule:
    category: str
    keywords: Tuple[str, ...]  # canonical keyword fragments

# router_ssot_v1: 단순 키워드 매칭(결정론)
RULES: List[Rule] = [
    Rule(category="MEDICAL", keywords=("증상", "부작용", "치료", "질병", "약", "수술", "통증", "진단")),
    Rule(category="FINANCE", keywords=("주가", "환율", "금리", "투자", "채권", "주식", "코인", "경제")),
    Rule(category="HISTORY", keywords=("연도", "왕", "전쟁", "혁명", "시대", "역사", "고대", "근대")),
    Rule(category="SCIENCE", keywords=("물리", "화학", "생물", "공식", "실험", "우주", "에너지")),
]

DEFAULT_CATEGORY = "GENERAL"

def route_category(question: str) -> str:
    q = canonicalize(question)
    if not q:
        return DEFAULT_CATEGORY

    # 결정론: RULES 순서대로 첫 매칭 채택
    for r in RULES:
        for kw in r.keywords:
            if kw in q:
                return r.category
    return DEFAULT_CATEGORY
