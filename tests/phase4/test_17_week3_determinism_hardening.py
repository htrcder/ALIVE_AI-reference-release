from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_resolve_conflicts_independent_of_edges_order_and_meta_order():
    # 같은 충돌인데 edges 순서/ node_meta 순서가 바뀌어도 winner 동일해야 함
    e_a = Edge(1, 1, 10, "ROUTED_TO")
    e_b = Edge(1, 1, 11, "ROUTED_TO")

    meta_a = NodeMeta(x=1, y=1, a=0xC0, t_bake=1, layer=1)

    lm1 = LogicMap(
        nodes=((1, 1),),
        edges=(e_a, e_b),
        adjacency=((1, 1, 10),),
        node_meta=(meta_a,),
    )
    lm2 = LogicMap(
        nodes=((1, 1),),
        edges=(e_b, e_a),              # edges 순서 반전
        adjacency=((1, 1, 10),),
        node_meta=(meta_a,),           # meta는 동일
    )

    r1 = Reasoner(lm1)
    r2 = Reasoner(lm2)

    w1 = r1.resolve_conflicts(t_now=1000)[0].shard_id
    w2 = r2.resolve_conflicts(t_now=1000)[0].shard_id
    assert w1 == w2 == 10


def test_resolve_conflicts_ignores_adjacency_order():
    # adjacency 순서가 바뀌어도 winner 동일해야 함
    e_a = Edge(2, 2, 20, "ROUTED_TO")
    e_b = Edge(2, 2, 21, "ROUTED_TO")

    meta = NodeMeta(x=2, y=2, a=0x80, t_bake=2, layer=1)

    lm1 = LogicMap(
        nodes=((2, 2),),
        edges=(e_a, e_b),
        adjacency=((2, 2, 20), (2, 2, 21)),
        node_meta=(meta,),
    )
    lm2 = LogicMap(
        nodes=((2, 2),),
        edges=(e_a, e_b),
        adjacency=((2, 2, 21), (2, 2, 20)),  # adjacency 순서만 반전
        node_meta=(meta,),
    )

    r1 = Reasoner(lm1)
    r2 = Reasoner(lm2)

    w1 = r1.resolve_conflicts(t_now=1000)[0].shard_id
    w2 = r2.resolve_conflicts(t_now=1000)[0].shard_id
    assert w1 == w2 == 20

