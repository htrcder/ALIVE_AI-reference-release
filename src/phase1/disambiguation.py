# src/phase1/disambiguation.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from src.phase1.alias import canonicalize

@dataclass(frozen=True)
class Sense:
    sense_id: str
    tag16: int
    keywords: Tuple[str, ...]  # 문맥 키워드

def choose_sense(
    question: str,
    senses: List[Sense],
    *,
    context_keywords: Dict[str, int] | None = None,
    required_tag16: int | None = None,
) -> Sense | None:
    """
    Phase1 W4-T4 (뼈대):
    - Context scan: 주변 단어(키워드 포함 여부)로 점수
    - Tag density matching: required_tag16 있으면 우선
    - alias와 충돌 시 disambiguation 우선(여기선 alias 사용 안 함)
    """
    q = canonicalize(question)
    if not q or not senses:
        return None

    best = None
    best_score = -1

    for s in senses:
        score = 0
        for kw in s.keywords:
            if kw in q:
                score += 2
        if context_keywords:
            for kw, w in context_keywords.items():
                if kw in q:
                    score += int(w)

        if required_tag16 is not None and s.tag16 == required_tag16:
            score += 3  # 태그 일치 가산

        if score > best_score:
            best_score = score
            best = s

    return best
