from src.goal2.tiebreak import load_tiebreak_spec


def test_tiebreak_loads_from_mathlock_spec():
    spec = load_tiebreak_spec()
    assert isinstance(spec.order, list)
    assert len(spec.order) > 0
