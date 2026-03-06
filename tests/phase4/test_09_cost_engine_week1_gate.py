from dataclasses import dataclass

from src.phase4.cost_engine import CostEngine


@dataclass(frozen=True)
class FakeEdge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_cost_engine_intent_changes_choice_deterministic():
    # 같은 후보 집합에서, 질문 의도에 따라 best 선택이 바뀌어야 한다. (Week1 Gate)
    edges = [
        FakeEdge(0, 0, 1, "DEFAULT"),
        FakeEdge(0, 0, 2, "NEGATIVE_EFFECT"),
    ]

    # 부작용 질문 → NEGATIVE_EFFECT를 선택해야 함
    best = CostEngine.choose_best(edges, question="부작용 뭐임?")
    assert best is not None
    best_edge, _ = best
    assert best_edge.relation == "NEGATIVE_EFFECT"

    # 일반 질문 → DEFAULT를 선택해야 함
    best2 = CostEngine.choose_best(edges, question="이거 뭐야?")
    assert best2 is not None
    best_edge2, _ = best2
    assert best_edge2.relation == "DEFAULT"

    # 결정론: 반복해도 동일
    for _ in range(50):
        b = CostEngine.choose_best(edges, question="부작용 뭐임?")
        assert b is not None
        assert b[0].relation == "NEGATIVE_EFFECT"
