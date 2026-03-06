from src.phase4.layer_resolver import Candidate, LayerResolver


def test_layer_weight_mapping():
    assert LayerResolver.layer_weight(0) == 2
    assert LayerResolver.layer_weight(1) == 1
    assert LayerResolver.layer_weight(2) == 0
    assert LayerResolver.layer_weight(99) == 0


def test_non_inversion_guard_fact_wins_over_time():
    t_now = 1000
    fact_old = Candidate(layer=1, a=0xC0, t_bake=1, key="fact")
    unconf_new = Candidate(layer=1, a=0x80, t_bake=999, key="unconf")

    winner = LayerResolver.resolve([fact_old, unconf_new], t_now=t_now)
    assert winner == fact_old


def test_rumor_excluded_from_final_candidates():
    t_now = 100
    rumor = Candidate(layer=0, a=0x40, t_bake=99, key="rumor")
    unconf = Candidate(layer=0, a=0x80, t_bake=1, key="unconf")
    winner = LayerResolver.resolve([rumor, unconf], t_now=t_now)
    assert winner == unconf


def test_time_breaker_latest_t_bake_when_layer_and_a_equal():
    t_now = 1000
    a = 0x80
    c1 = Candidate(layer=1, a=a, t_bake=100, key="a")
    c2 = Candidate(layer=1, a=a, t_bake=200, key="b")
    winner = LayerResolver.resolve([c1, c2], t_now=t_now)
    assert winner == c2
    