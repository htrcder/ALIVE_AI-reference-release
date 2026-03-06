from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_reverse_lookup():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 5)
    idx.set_shard(2, 2, 5)
    idx.set_shard(3, 3, 7)

    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(logic_map)

    assert r.find_nodes_by_shard(5) == [(1, 1), (2, 2)]
    assert r.find_nodes_by_shard(7) == [(3, 3)]
    assert r.find_nodes_by_shard(9) == []
