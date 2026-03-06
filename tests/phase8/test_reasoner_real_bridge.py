from src.phase8.reasoner_adapter import ReasonerAdapter


def test_reasoner_bridge_success():
    def fake_reasoner(q: str) -> str:
        return f"REAL:{q}"

    adapter = ReasonerAdapter(reasoner_fn=fake_reasoner)
    r = adapter.ask("abc")

    assert r.status == "OK"
    assert r.answer == "REAL:abc"


def test_reasoner_bridge_exception():
    def bad_reasoner(q: str) -> str:
        raise RuntimeError("boom")

    adapter = ReasonerAdapter(reasoner_fn=bad_reasoner)
    r = adapter.ask("abc")

    assert r.status == "UNKNOWN"
    assert r.answer == "UNKNOWN"
