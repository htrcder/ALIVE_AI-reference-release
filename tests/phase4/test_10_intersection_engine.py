from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.intersection_engine import IntersectionEngine


def test_intersection_virtual_edges_created():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 5)
    idx.set_shard(2, 2, 5)
    idx.set_shard(3, 3, 7)

    lm = LogicMapBuilder.build_logic_map(idx)
    virtual_edges = IntersectionEngine.build_virtual_edges(lm)

    assert len(virtual_edges) == 1
    ve = virtual_edges[0]
    assert ve.source == (1, 1)
    assert ve.target == (2, 2)
    assert ve.relation == "INTERSECTION"
