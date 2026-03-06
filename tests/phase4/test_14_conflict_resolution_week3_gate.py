from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_resolve_conflicts_fact_wins_non_inversion():
    e_fact = Edge(x=1, y=1, shard_id=10, relation="ROUTED_TO")
    e_unco = Edge(x=1, y=1, shard_id=11, relation="ROUTED_TO")

    lm = LogicMap(
        nodes=((1, 1),),
        edges=(e_fact, e_unco),
        adjacency=((1, 1, 10),),
        node_meta=(
            NodeMeta(x=1, y=1, a=0xC0, t_bake=1, layer=1),
        ),
    )
    r = Reasoner(lm)

    winners = r.resolve_conflicts(t_now=1000)
    assert len(winners) == 1
    assert winners[0].shard_id == 10


def test_resolve_conflicts_deterministic_order():
    e1 = Edge(x=2, y=2, shard_id=20, relation="ROUTED_TO")
    e2 = Edge(x=2, y=2, shard_id=21, relation="ROUTED_TO")

    lm1 = LogicMap(
        nodes=((2, 2),),
        edges=(e1, e2),
        adjacency=((2, 2, 20),),
        node_meta=(NodeMeta(x=2, y=2, a=0x80, t_bake=1, layer=1),),
    )
    lm2 = LogicMap(
        nodes=((2, 2),),
        edges=(e2, e1),
        adjacency=((2, 2, 20),),
        node_meta=(NodeMeta(x=2, y=2, a=0x80, t_bake=1, layer=1),),
    )

    r1 = Reasoner(lm1)
    r2 = Reasoner(lm2)

    w1 = r1.resolve_conflicts(t_now=1000)[0].shard_id
    w2 = r2.resolve_conflicts(t_now=1000)[0].shard_id
    assert w1 == w2 == 20
