from src.goal2.tiebreak import make_tiebreak_key_fn


def test_tiebreak_prefers_higher_primary_score():
    k = make_tiebreak_key_fn()
    items = [
        {"primary_score": 0.1, "independent_sources_plus": 5, "published_at": 200, "source_url": "b", "claim_key": "b"},
        {"primary_score": 0.9, "independent_sources_plus": 1, "published_at": 100, "source_url": "a", "claim_key": "a"},
    ]
    ranked = sorted(items, key=k)
    assert ranked[0]["primary_score"] == 0.9


def test_tiebreak_then_independent_sources_plus():
    k = make_tiebreak_key_fn()
    items = [
        {"primary_score": 1.0, "independent_sources_plus": 1, "published_at": 100, "source_url": "a", "claim_key": "a"},
        {"primary_score": 1.0, "independent_sources_plus": 2, "published_at": 50, "source_url": "z", "claim_key": "z"},
    ]
    ranked = sorted(items, key=k)
    assert ranked[0]["independent_sources_plus"] == 2


def test_tiebreak_then_newer_published_at_none_oldest():
    k = make_tiebreak_key_fn()
    items = [
        {"primary_score": 1.0, "independent_sources_plus": 1, "published_at": None, "source_url": "a", "claim_key": "a"},
        {"primary_score": 1.0, "independent_sources_plus": 1, "published_at": 10, "source_url": "b", "claim_key": "b"},
    ]
    ranked = sorted(items, key=k)
    assert ranked[0]["published_at"] == 10
