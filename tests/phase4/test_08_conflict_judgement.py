import pytest
from src.phase3.logic_map_builder import Edge, LogicMap
from src.phase4.reasoner import Reasoner, ConflictError


def test_conflict_judgement_raises():
    lm = LogicMap(
        nodes=((1, 1),),
        edges=(
            Edge(x=1, y=1, shard_id=5, relation="ROUTED_TO"),
            Edge(x=1, y=1, shard_id=7, relation="ROUTED_TO"),
        ),
        adjacency=((1, 1, 5),),
    )

    r = Reasoner(lm)
    with pytest.raises(ConflictError):
        r.assert_no_conflicts()
