from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_winners_only_blocks_loser_path():
    e1 = Edge(1, 1, 10, "ROUTED_TO")
    e2 = Edge(1, 1, 11, "ROUTED_TO")

    meta = NodeMeta(x=1, y=1, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((1, 1),),
        edges=(e1, e2),
        adjacency=((1, 1, 10),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)

    assert r.path_exists(1, 1, 1, 1, winners_only=True) is True
