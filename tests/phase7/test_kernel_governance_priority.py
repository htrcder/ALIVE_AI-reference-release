from src.phase7.kernel import Kernel, KernelState


def test_governance_has_priority_over_user():
    k = Kernel()
    k.step()
    k.step()
    assert k.state == KernelState.IDLE

    k.submit("u1")
    k.submit_governance("g0")

    k.step()
    assert k.state == KernelState.RESPOND
    k.step()
    assert k.last_answer == "OK:g0"
