from src.runtime.llm_client import MockLLMClient
from src.phase8.translator import make_exportv5_for_question


def test_question_not_injected_anywhere():
    exportv5 = make_exportv5_for_question("hello")
    # validate_exportv5는 MockLLMClient 내부에서 호출됨
    MockLLMClient().generate(exportv5)  # must not raise
