import pytest
from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder


def test_logic_map_is_immutable():
    idx = SplitRuleIndex()
    idx.set_shard(1, 1, 2)

    lm = LogicMapBuilder.build_logic_map(idx)

    with pytest.raises(Exception):
        lm.nodes += ((9, 9),)

    with pytest.raises(Exception):
        lm.edges += ()
