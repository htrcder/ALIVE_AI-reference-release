from src.phase7.kernel import Kernel, KernelState


def test_input_has_priority_over_maint():
    k = Kernel()
    k.step()  # BOOT->RECOVERY
    k.step()  # RECOVERY->IDLE
    assert k.state == KernelState.IDLE

    k.maint_q.append("m1")
    k.submit("q1")

    k.step()
    assert k.state == KernelState.RESPOND


def test_maint_runs_when_only_maint():
    k = Kernel()
    k.step()
    k.step()
    assert k.state == KernelState.IDLE

    k.maint_q.append("m1")
    k.step()
    assert k.state == KernelState.MAINT
