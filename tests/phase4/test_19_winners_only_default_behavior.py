from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_winners_only_default_keeps_old_behavior():
    e1 = Edge(5, 5, 50, "ROUTED_TO")

    meta = NodeMeta(x=5, y=5, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((5, 5),),
        edges=(e1,),
        adjacency=((5, 5, 50),),
        node_meta=(meta,),
    )

    r = Reasoner(lm)

    # 기본 호출과 winners_only=False는 동일해야 함
    assert r.path_exists(5, 5, 5, 5) is True
    assert r.path_exists(5, 5, 5, 5, winners_only=False) is True
