from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_ok_returns_without_retry():
    e1 = Edge(8, 8, 80, "ROUTED_TO")
    meta = NodeMeta(x=8, y=8, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((8, 8),),
        edges=(e1,),
        adjacency=((8, 8, 80),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)
    resp = r.respond_with_qc((8, 8), (8, 8), retries=5)

    assert resp.status == "OK"
