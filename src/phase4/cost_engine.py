from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional, Protocol, Tuple


class EdgeLike(Protocol):
    x: int
    y: int
    shard_id: int
    relation: str


@dataclass(frozen=True)
class IntentVector:
    """Phase4 Week3 확장: 다중 의도 벡터(결정론)."""
    weights: Dict[str, float]  # relation -> weight


class CostEngine:
    # 명세 기본값
    W_MATCH_HIT: float = 5.0
    W_MATCH_MISS: float = 1.0
    W_BIAS: float = 1.0

    # Phase3에서 아직 G/A를 안 주므로 결정론 default
    DEFAULT_G_NORM: float = 0.5
    DEFAULT_A_NORM: float = 0.75

    @staticmethod
    def extract_intent(question: str) -> IntentVector:
        w: Dict[str, float] = {}
        q = question or ""

        # Week3 확장: relation weight 확장(최소 세트)
        if "부작용" in q or "나쁜" in q or "역효과" in q:
            w["NEGATIVE_EFFECT"] = 1.0
        if "원인" in q:
            w["CAUSE"] = 1.0
        if "과정" in q:
            w["PROCESS"] = 1.0
        if "결과" in q or "영향" in q:
            w["RESULT"] = 1.0

        if not w:
            w["DEFAULT"] = 1.0

        return IntentVector(weights=w)

    @classmethod
    def w_match(cls, edge_relation: str, intent: IntentVector) -> float:
        iw = intent.weights.get(edge_relation)
        if iw is None:
            return cls.W_MATCH_MISS
        return cls.W_MATCH_HIT * float(iw)

    @classmethod
    def cost(cls, edge: EdgeLike, intent: IntentVector) -> float:
        g = cls.DEFAULT_G_NORM
        a = cls.DEFAULT_A_NORM
        wm = cls.w_match(edge.relation, intent)
        denom = (g * wm) + (a * cls.W_BIAS)
        return 1.0 / denom

    @classmethod
    def choose_best(cls, edges: Iterable[EdgeLike], question: str) -> Optional[Tuple[EdgeLike, float]]:
        intent = cls.extract_intent(question)
        best_edge: Optional[EdgeLike] = None
        best_cost: Optional[float] = None

        edges_sorted = sorted(edges, key=lambda e: (e.x, e.y, e.relation, e.shard_id))

        for e in edges_sorted:
            c = cls.cost(e, intent)
            if best_cost is None or c < best_cost:
                best_cost = c
                best_edge = e

        if best_edge is None or best_cost is None:
            return None
        return best_edge, best_cost
