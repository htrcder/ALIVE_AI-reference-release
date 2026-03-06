from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass(frozen=True)
class TruthChannel:
    """
    v4.1 Truth Channel (결정론 비교 대상)

    - verdict: "OK" | "UNKNOWN"
    - reason: UNKNOWN일 때 사유 코드
    - cited_claim_ids: Expression이 참조해야 하는 claim id들(문자열 기반)
    - confidence: 0~1 (현재는 최소 구현: OK=1.0, UNKNOWN=0.0)
    """
    verdict: str
    reason: str
    cited_claim_ids: List[str]
    confidence: float

    def to_json_obj(self) -> Dict[str, Any]:
        return {
            "verdict": self.verdict,
            "reason": self.reason,
            "cited_claim_ids": list(self.cited_claim_ids),
            "confidence": float(self.confidence),
        }

    def canonical_json(self) -> str:
        # 결정론: sort_keys + separators 고정
        return json.dumps(
            self.to_json_obj(),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )

    def cithash_hex(self) -> str:
        h = hashlib.sha256(self.canonical_json().encode("utf-8")).hexdigest()
        return h