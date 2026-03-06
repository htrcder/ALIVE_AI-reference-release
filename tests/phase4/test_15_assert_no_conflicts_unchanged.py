from dataclasses import dataclass
import pytest

from src.phase4.reasoner import Reasoner, ConflictError
from src.phase3.logic_map_builder import LogicMap


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_assert_no_conflicts_still_raises():
    e1 = Edge(x=3, y=3, shard_id=30, relation="ROUTED_TO")
    e2 = Edge(x=3, y=3, shard_id=31, relation="ROUTED_TO")

    lm = LogicMap(
        nodes=((3, 3),),
        edges=(e1, e2),
        adjacency=((3, 3, 30),),
    )
    r = Reasoner(lm)

    with pytest.raises(ConflictError):
        r.assert_no_conflicts()
