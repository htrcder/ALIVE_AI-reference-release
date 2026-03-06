from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_expand_connected_nodes():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 5)
    idx.set_shard(2, 2, 5)
    idx.set_shard(3, 3, 7)

    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(logic_map)

    assert r.expand_connected_nodes(1, 1) == [(1, 1), (2, 2)]
    assert r.expand_connected_nodes(3, 3) == [(3, 3)]
    assert r.expand_connected_nodes(9, 9) == []
