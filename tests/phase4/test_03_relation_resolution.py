from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_relation_resolution():
    idx = SplitRuleIndex()
    idx.set_shard(4, 4, 10)

    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(logic_map)

    assert r.resolve_by_relation(4, 4, "ROUTED_TO") == 10
    assert r.resolve_by_relation(4, 4, "UNKNOWN") is None
