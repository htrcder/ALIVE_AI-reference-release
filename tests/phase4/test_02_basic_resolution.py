from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_basic_resolution():
    idx = SplitRuleIndex()
    idx.set_shard(2, 2, 9)

    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(logic_map)

    assert r.resolve_shard(2, 2) == 9
    assert r.resolve_shard(1, 1) is None
