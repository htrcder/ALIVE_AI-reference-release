from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_response_engine_unknown_on_disconnect():
    e1 = Edge(3, 3, 30, "ROUTED_TO")
    meta = NodeMeta(x=3, y=3, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((3, 3), (9, 9)),
        edges=(e1,),
        adjacency=((3, 3, 30),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)

    resp = r.respond_with_qc((3, 3), (9, 9))

    assert resp.status == "UNKNOWN"
