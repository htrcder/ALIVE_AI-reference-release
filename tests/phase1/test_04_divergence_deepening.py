from src.phase1.divergence import DivergenceState, add_signal, apply_deepening

def test_divergence_deepening_and_focus_node():
    st = DivergenceState()
    max_loops = 4

    add_signal(st, node_id="N1", weight=0.4)
    assert st.focus_node is None
    assert apply_deepening(max_loops, st) == 4

    add_signal(st, node_id="N2", weight=0.7)  # total 1.1 triggers
    assert st.focus_node == "N2"
    assert apply_deepening(max_loops, st) == 6

def test_max_loops_hard_clamp():
    st = DivergenceState(score=10.0, focus_node="X")
    assert apply_deepening(9, st) == 10
    assert apply_deepening(10, st) == 10
