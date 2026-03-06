from src.goal2.engine.router import evaluate_claims_router, NullEvidenceProvider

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

def test_router_is_deterministic_without_evidence():
    as_of = 1_700_000_000
    claims = [_claim("c1"), _claim("c2"), _claim("c3")]

    r1 = evaluate_claims_router(
        claims, as_of_unix=as_of, evidence_provider=NullEvidenceProvider()
    )
    r2 = evaluate_claims_router(
        claims, as_of_unix=as_of, evidence_provider=NullEvidenceProvider()
    )

    assert r1 == r2
