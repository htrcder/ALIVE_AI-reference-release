from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_retry_exhausted_appends_marker():
    e1 = Edge(6, 6, 60, "ROUTED_TO")
    meta = NodeMeta(x=6, y=6, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((6, 6), (9, 9)),
        edges=(e1,),
        adjacency=((6, 6, 60),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)

    resp = r.respond_with_qc((6, 6), (9, 9), retries=1)

    assert resp.status == "UNKNOWN"
    assert resp.detail.endswith(":exhausted")
