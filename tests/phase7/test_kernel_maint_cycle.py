from src.phase7.kernel import Kernel, KernelState


def test_maint_consumes_and_returns_idle():
    k = Kernel()
    k.step()
    k.step()
    assert k.state == KernelState.IDLE

    k.maint_q.append("m1")
    k.step()
    assert k.state == KernelState.MAINT

    k.step()
    assert k.state == KernelState.IDLE
    assert k.maint_q == []
