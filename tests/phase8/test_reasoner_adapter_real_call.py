from src.phase8.reasoner_adapter import ReasonerAdapter, AskResult


def test_adapter_custom_fn_called():
    def fake_reasoner(q: str) -> AskResult:
        return AskResult(status="OK", answer=f"R:{q}")

    adapter = ReasonerAdapter(fn=fake_reasoner)
    r = adapter.ask("abc")

    assert r.status == "OK"
    assert r.answer == "R:abc"
