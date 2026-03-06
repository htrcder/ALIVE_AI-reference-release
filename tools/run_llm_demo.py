from __future__ import annotations

from src.agent import ReasonerOutput, explain_v4_1
from src.runtime.real_llm_client import RealLLMClient, RealLLMConfig


def min_exportv5():
    return {"meta": {"timestamp": 123, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def main() -> int:
    llm = RealLLMClient(RealLLMConfig(endpoint="http://127.0.0.1:8001/llm", timeout_sec=2.0))
    r = explain_v4_1(min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=True, llm=llm)

    print("== Truth ==")
    print(r.truth.canonical_json())
    print("== Rendered ==")
    print(r.rendered_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())