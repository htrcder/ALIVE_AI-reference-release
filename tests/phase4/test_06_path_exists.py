from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_path_exists():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 5)
    idx.set_shard(2, 2, 5)
    idx.set_shard(3, 3, 7)

    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(logic_map)

    assert r.path_exists(1, 1, 2, 2) is True
    assert r.path_exists(1, 1, 3, 3) is False
    assert r.path_exists(1, 1, 1, 1) is True
