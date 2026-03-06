from src.phase2.split_rules import SplitRuleIndex
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner


def test_path_exists_deterministic(tmp_path):
    idx = SplitRuleIndex()
    # 같은 shard로 연결된 노드들 (순서 섞어서 입력)
    idx.set_shard(2, 2, 5)
    idx.set_shard(1, 1, 5)
    idx.set_shard(3, 3, 5)

    lm = LogicMapBuilder.build_logic_map(idx)
    r = Reasoner(lm)

    # 여러 번 실행해도 결과 동일해야 함
    for _ in range(20):
        assert r.path_exists(1, 1, 3, 3) is True
