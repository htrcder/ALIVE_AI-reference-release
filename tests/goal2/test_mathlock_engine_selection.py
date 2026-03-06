from src.goal2.engine.mathlock_engine import evaluate_claims_mathlock
from src.goal2.scoring import Evidence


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


def test_engine_selects_verified_over_rumor():
    as_of = 1_700_000_000
    c1 = _claim("c1")
    c2 = _claim("c2")

    # c1: two strong independent supports -> should be VERIFIED (per spec thresholds)
    e1 = Evidence(
        claim_key="c1",
        supports=1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://a.example",
        source_id="a.example",
    )
    e2 = Evidence(
        claim_key="c1",
        supports=1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://b.example",
        source_id="b.example",
    )

    # c2: weak/old support -> likely RUMOR
    e3 = Evidence(
        claim_key="c2",
        supports=1,
        source_tier="D",
        evidence_type="statement",
        published_at=as_of - 86400 * 3650,  # very old
        retrieval_at=as_of,
        source_url="https://c.example",
        source_id="c.example",
    )

    out = evaluate_claims_mathlock(
        [c1, c2],
        evidences_by_claim_id={
            "c1": (e1, e2),
            "c2": (e3,),
        },
        as_of_unix=as_of,
    )
    assert out.status == "OK"
    assert out.selected_claim_id == "c1"
    assert out.confidence > 0.0


def test_engine_returns_conflict_on_disputed_best():
    as_of = 1_700_000_000
    c1 = _claim("c1")

    # Make active_conflict: strong plus and strong minus
    plus = Evidence(
        claim_key="c1",
        supports=1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://a.example",
        source_id="a.example",
    )
    minus = Evidence(
        claim_key="c1",
        supports=-1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://b.example",
        source_id="b.example",
    )

    out = evaluate_claims_mathlock(
        [c1],
        evidences_by_claim_id={"c1": (plus, minus)},
        as_of_unix=as_of,
    )
    assert out.status == "CONFLICT"
    assert out.selected_claim_id is None
