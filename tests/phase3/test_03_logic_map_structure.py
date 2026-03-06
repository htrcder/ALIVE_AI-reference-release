from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_logic_map_structure_deterministic():
    idx = SplitRuleIndex()
    idx.set_shard(2, 2, 5)
    idx.set_shard(1, 1, 3)

    logic_map = LogicMapBuilder.build_logic_map(idx)

    assert logic_map.nodes == ((1, 1), (2, 2))
    assert len(logic_map.edges) == 2
    assert logic_map.edges[0].relation == "ROUTED_TO"
    assert logic_map.edges[1].relation == "ROUTED_TO"
