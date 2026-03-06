from __future__ import annotations

from typing import Any, Dict

from src.runtime.llm_client import MockLLMClient, AbortError
from dataclasses import dataclass

import hashlib


@dataclass(frozen=True)
class AskResult:
    status: str  # "OK" | "UNKNOWN"
    answer: str


def make_min_exportv5() -> Dict[str, Any]:
    return {
        "meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0},
        "nodes": [],
        "edges": [],
    }


def make_exportv5_for_question(question: str) -> Dict[str, Any]:
    # deterministic id (python hash 금지)
    h = hashlib.sha256(question.encode("utf-8")).hexdigest()[:12]
    node_id = f"q_{h}"

    return {
        "meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0},
        "nodes": [
            {"id": node_id, "label": question},
        ],
        "edges": [],
    }


class StrictTranslator:
    def __init__(self, llm: MockLLMClient | None = None) -> None:
        self.llm = llm or MockLLMClient()

    def translate(self) -> AskResult:
        exportv5 = make_exportv5_for_question("DONT_INJECT")

        try:
            r = self.llm.generate(exportv5)
            return AskResult(status="OK", answer=r.text)
        except AbortError:
            return AskResult(status="UNKNOWN", answer="UNKNOWN")
