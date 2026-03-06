import pytest

@pytest.mark.skip(reason="E2E replay gate requires integration with your SSOT/kernel runtime.")
def test_p_replay_e2e():
    assert False
