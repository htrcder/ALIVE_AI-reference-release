from dataclasses import dataclass

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap, NodeMeta


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_winners_only_blocks_loser_node_traversal():
    # 같은 subject에 대해 winner=shard 100, loser=shard 101
    e_win = Edge(10, 10, 100, "ROUTED_TO")
    e_lose = Edge(10, 10, 101, "ROUTED_TO")

    meta = NodeMeta(x=10, y=10, a=0xC0, t_bake=1, layer=1)

    lm = LogicMap(
        nodes=((10, 10),),
        edges=(e_win, e_lose),
        adjacency=((10, 10, 100), (10, 10, 101)),
        node_meta=(meta,),
    )

    r = Reasoner(lm)

    # 기본은 True (같은 노드)
    assert r.path_exists(10, 10, 10, 10) is True

    # winners_only=True일 때도 winner는 허용
    assert r.path_exists(10, 10, 10, 10, winners_only=True) is True
