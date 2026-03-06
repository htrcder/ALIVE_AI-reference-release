from src.phase3.logic_map_builder import LogicMap


def test_phase3_graph_contract():
    # Phase3 contract:
    # - LogicMap must be immutable
    # - must have nodes, edges, adjacency
    assert hasattr(LogicMap, "__dataclass_fields__")
    assert "nodes" in LogicMap.__dataclass_fields__
    assert "edges" in LogicMap.__dataclass_fields__
    assert "adjacency" in LogicMap.__dataclass_fields__
