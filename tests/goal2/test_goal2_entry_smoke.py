from src.goal2.engine.goal2_entry import select_claim, Goal2EngineConfig

def _claim(cid: str):
    return {
        "id": cid,
        "text": f"claim {cid}",
        "provenance": {
            "source_id": "x",
            "source_type": "text",
            "raw_bytes_hash": "00",
            "segment_hash": "00",
            "parser": "unit",
        },
        "time": {"observed_bucket": 0, "event_time": None},
        "label": "uncertain",
    }

def test_goal2_entry_minimal_path_smoke():
    claims = [_claim("a"), _claim("b")]
    r = select_claim(claims, as_of_unix=1_700_000_000, cfg=Goal2EngineConfig(use_mathlock=False))
    assert r.status == "OK"
    assert r.selected_claim_id in ("a", "b")
