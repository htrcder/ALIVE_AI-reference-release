from src.phase7.kernel import Kernel, KernelState


def test_kernel_state_transitions_boot_to_idle():
    k = Kernel()
    assert k.state == KernelState.BOOT
    k.step()
    assert k.state == KernelState.RECOVERY
    k.step()
    assert k.state == KernelState.IDLE
