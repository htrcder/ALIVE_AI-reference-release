from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_unknown_detail_includes_missing_link():
    e1 = Edge(4, 4, 40, "ROUTED_TO")
    meta = NodeMeta(x=4, y=4, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((4, 4), (9, 9)),
        edges=(e1,),
        adjacency=((4, 4, 40),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)
    resp = r.respond_with_qc((4, 4), (9, 9))

    assert resp.status == "UNKNOWN"
    assert ":" in resp.detail
