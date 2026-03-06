from dataclasses import dataclass
from src.phase4.cost_engine import CostEngine


@dataclass(frozen=True)
class E:
    x: int
    y: int
    shard_id: int
    relation: str


def test_intent_vector_prefers_negative_effect_on_side_effect_question():
    edges = [
        E(x=0, y=0, shard_id=1, relation="DEFAULT"),
        E(x=0, y=1, shard_id=1, relation="NEGATIVE_EFFECT"),
    ]

    best, _ = CostEngine.choose_best(edges, question="부작용 알려줘")
    assert best.relation == "NEGATIVE_EFFECT"


def test_intent_vector_default_when_no_keywords():
    intent = CostEngine.extract_intent("hello")
    assert intent.weights == {"DEFAULT": 1.0}
