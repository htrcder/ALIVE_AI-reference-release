from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_relation_field_exists():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 9)

    edges = LogicMapBuilder.build_edges(idx)

    assert hasattr(edges[0], "relation")
    assert edges[0].relation == "ROUTED_TO"
