from src.phase3.logic_map_builder import Edge, LogicMap
from src.phase4.reasoner import Reasoner


def test_path_exists_via_intersection_virtual_edge():
    # (1,1)과 (2,2)는 shard=5로 연결됨
    # (2,2)와 (3,3)는 shard=7로 연결됨
    # Virtual intersection은 shard 그룹별로 생기므로:
    # - shard=5: (1,1)-(2,2) virtual
    # - shard=7: (2,2)-(3,3) virtual
    # 따라서 (1,1) -> (3,3) 경로가 존재해야 함 (2,2를 통해)
    lm = LogicMap(
        nodes=((1, 1), (2, 2), (3, 3)),
        edges=(
            Edge(x=1, y=1, shard_id=5, relation="ROUTED_TO"),
            Edge(x=2, y=2, shard_id=5, relation="ROUTED_TO"),
            Edge(x=2, y=2, shard_id=7, relation="ROUTED_TO"),
            Edge(x=3, y=3, shard_id=7, relation="ROUTED_TO"),
        ),
        adjacency=((1, 1, 5), (2, 2, 5), (2, 2, 7), (3, 3, 7)),
    )

    r = Reasoner(lm)
    assert r.path_exists(1, 1, 3, 3) is True
