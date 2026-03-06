from dataclasses import dataclass
import pytest

from src.phase4.reasoner import Reasoner
from src.phase3.logic_map_builder import LogicMap


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str


def test_conflict_resolution_requires_metadata():
    e1 = Edge(1, 1, 10, "ROUTED_TO")
    e2 = Edge(1, 1, 11, "ROUTED_TO")

    lm = LogicMap(
        nodes=((1, 1),),
        edges=(e1, e2),
        adjacency=((1, 1, 10),),
        # node_meta intentionally missing
        node_meta=(),
    )

    r = Reasoner(lm)

    with pytest.raises(RuntimeError):
        r.resolve_conflicts(t_now=1000)
