from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_logic_map_has_adjacency():
    idx = SplitRuleIndex()
    idx.set_shard(3, 3, 7)
    idx.set_shard(1, 1, 2)

    lm = LogicMapBuilder.build_logic_map(idx)

    assert lm.adjacency == ((1, 1, 2), (3, 3, 7))
