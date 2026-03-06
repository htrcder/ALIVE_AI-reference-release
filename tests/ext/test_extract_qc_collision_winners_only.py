# tests/ext/test_extract_qc_collision_winners_only.py
from src.extract import promote_with_qc_and_winners_only


def test_winners_only_reduces_conflict_edges():
    e = {
        "meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0},
        "nodes": [{"x": 1, "y": 1, "layer": 2, "a": 4, "t_bake": 1}],
        "edges": [
            {"x": 1, "y": 1, "relation": "ROUTED_TO", "shard_id": 0},
            {"x": 1, "y": 1, "relation": "ROUTED_TO", "shard_id": 1},
        ],
    }

    r = promote_with_qc_and_winners_only(
        e, t_now=10**9, qc_start=(1, 1), qc_target=(1, 1), question="test"
    )
    assert r.status == "OK"
    assert len(r.exportv5["edges"]) == 1


def test_conflict_unresolved_returns_unknown_when_metadata_missing():
    e = {
        "meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0},
        "nodes": [],
        "edges": [
            {"x": 1, "y": 1, "relation": "ROUTED_TO", "shard_id": 0},
            {"x": 1, "y": 1, "relation": "ROUTED_TO", "shard_id": 1},
        ],
    }

    r = promote_with_qc_and_winners_only(
        e, t_now=10**9, qc_start=(1, 1), qc_target=(1, 1), question="test"
    )
    assert r.status == "UNKNOWN"
    assert "conflict_unresolved" in r.detail
