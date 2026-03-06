from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_retries_zero_runs_once_and_exhausts():
    e1 = Edge(7, 7, 70, "ROUTED_TO")
    meta = NodeMeta(x=7, y=7, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((7, 7), (9, 9)),
        edges=(e1,),
        adjacency=((7, 7, 70),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)
    resp = r.respond_with_qc((7, 7), (9, 9), retries=0)

    assert resp.status == "UNKNOWN"
    assert resp.detail.endswith(":exhausted")
