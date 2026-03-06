from src.runtime.llm_client import MockLLMClient, AbortError
from src.phase8.translator import StrictTranslator, make_min_exportv5


def test_exportv5_top_level_keys_exact():
    llm = MockLLMClient()
    ok = make_min_exportv5()
    llm.generate(ok)  # no raise


def test_banned_key_aborts():
    llm = MockLLMClient()
    bad = make_min_exportv5()
    bad["meta"]["question"] = "NO"  # 금지 키

    try:
        llm.generate(bad)
        assert False, "must abort"
    except AbortError:
        pass


def test_translator_returns_unknown_on_abort():
    class BadLLM(MockLLMClient):
        def generate(self, exportv5):
            raise AbortError("forced")

    tr = StrictTranslator(llm=BadLLM())
    r = tr.translate()
    assert r.status == "UNKNOWN"
    assert r.answer == "UNKNOWN"
