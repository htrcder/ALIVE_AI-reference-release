from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_logic_map_builder_edges_sorted():
    idx = SplitRuleIndex()
    idx.set_shard(5, 5, 2)
    idx.set_shard(1, 1, 3)

    edges = LogicMapBuilder.build_edges(idx)

    assert edges[0].x == 1
    assert edges[0].y == 1
    assert edges[0].shard_id == 3
    assert edges[0].relation == "ROUTED_TO"

    assert edges[1].x == 5
    assert edges[1].y == 5
    assert edges[1].shard_id == 2
    assert edges[1].relation == "ROUTED_TO"
