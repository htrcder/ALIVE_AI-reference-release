from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_qc_connectivity_ok_same_node():
    e1 = Edge(1, 1, 10, "ROUTED_TO")
    meta = NodeMeta(x=1, y=1, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((1, 1),),
        edges=(e1,),
        adjacency=((1, 1, 10),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)
    res = r.qc_connectivity((1, 1), (1, 1))
    assert res.ok is True


def test_qc_connectivity_disconnected_returns_missing_link():
    # start=(2,2) target=(9,9) 연결이 없다고 가정되는 최소 케이스
    e1 = Edge(2, 2, 20, "ROUTED_TO")
    meta = NodeMeta(x=2, y=2, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((2, 2), (9, 9)),
        edges=(e1,),
        adjacency=((2, 2, 20),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)
    res = r.qc_connectivity((2, 2), (9, 9))
    assert res.ok is False
    assert res.missing_link is not None
