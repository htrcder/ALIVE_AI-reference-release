from src.goal2.engine.minimal_engine import evaluate_claims_minimal


def _claim(cid: str):
    return {
        "id": cid,
        "text": "x",
        "provenance": {
            "source_id": "s",
            "source_type": "url",
            "raw_bytes_hash": "a",
            "segment_hash": "b",
            "parser": "p",
        },
        "time": {"observed_bucket": 0, "event_time": None},
        "label": "fact",
    }


def test_minimal_engine_behavior():
    assert evaluate_claims_minimal([]).status == "UNKNOWN"

    r1 = evaluate_claims_minimal([_claim("abc")])
    assert r1.status == "OK"
    assert r1.selected_claim_id == "abc"

    # multiple -> still OK, deterministically picks one
    r2 = evaluate_claims_minimal([_claim("bbb"), _claim("aaa")])
    assert r2.status == "OK"
    assert r2.selected_claim_id in ("bbb", "aaa")
