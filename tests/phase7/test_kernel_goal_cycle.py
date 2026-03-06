from src.phase7.kernel import Kernel, KernelState


def test_goal_consumes_when_no_input():
    k = Kernel()
    k.step()
    k.step()
    assert k.state == KernelState.IDLE

    k.submit_goal("g1")
    k.step()
    assert k.state == KernelState.RESPOND

    k.step()
    assert k.state == KernelState.IDLE
    assert k.last_answer == "OK:g1"
