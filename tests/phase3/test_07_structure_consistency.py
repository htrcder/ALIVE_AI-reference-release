from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_edges_and_adjacency_same_length():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 2)
    idx.set_shard(2, 2, 3)

    lm = LogicMapBuilder.build_logic_map(idx)

    assert len(lm.edges) == len(lm.adjacency)
