from src.phase7.kernel import Kernel, KernelState


def test_respond_consumes_input_and_returns_idle():
    k = Kernel()
    k.step()
    k.step()
    assert k.state == KernelState.IDLE

    k.submit("hello")
    k.step()
    assert k.state == KernelState.RESPOND

    k.step()
    assert k.state == KernelState.IDLE
    assert k.last_answer == "OK:hello"
