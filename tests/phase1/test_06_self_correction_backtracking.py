import pytest
from src.phase1.correction import CorrectionState, try_repair, UnknownAnswer

def test_max_repairs_2_and_backtracking():
    st = CorrectionState()

    try_repair(st, has_voi_gain=False)
    assert st.repairs_used == 1
    assert st.backtracks == 1

    try_repair(st, has_voi_gain=True)
    assert st.repairs_used == 2
    assert st.backtracks == 1

    with pytest.raises(UnknownAnswer):
        try_repair(st, has_voi_gain=True)
