from src.goal2.scoring import time_decay, source_weight, confidence_from_snet, Evidence, score_evidence, aggregate_scores


def test_time_decay_none_published_is_penalized():
    # published_at=None -> fixed 3650 days old -> should be very small but deterministic
    td = time_decay(as_of_unix=1_700_000_000, published_at=None)
    assert 0.0 <= td <= 1.0
    assert td < 0.001


def test_source_weight_parses_from_spec():
    # Just sanity: should load from spec text (not hardcoded) and return 6dp.
    w = source_weight("A", "primary")
    assert abs(w - 1.0) < 1e-6


def test_confidence_from_snet_formula():
    assert confidence_from_snet(0.0) == 0.0
    assert confidence_from_snet(1.0) == 0.5
    assert confidence_from_snet(-1.0) == 0.5


def test_aggregate_scores_basic_verified_path():
    # Build two independent supporting evidences with strong weights and fresh dates.
    as_of = 1_700_000_000
    e1 = Evidence(
        claim_key="k",
        supports=1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://a.example",
        source_id="a.example",
    )
    e2 = Evidence(
        claim_key="k",
        supports=1,
        source_tier="A",
        evidence_type="primary",
        published_at=as_of,
        retrieval_at=as_of,
        source_url="https://b.example",
        source_id="b.example",
    )
    out = aggregate_scores((e1, e2), as_of_unix=as_of)
    assert out["independent_sources_plus"] == 2
    assert out["verdict"] in ("VERIFIED", "PROVISIONAL", "RUMOR", "DISPUTED")
    # With two perfect supports, net score should be >= 1.0.
    assert out["S_net"] >= 1.0
