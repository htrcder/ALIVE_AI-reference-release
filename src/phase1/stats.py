# src/phase1/stats.py
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


@dataclass
class StatsStore:
    """
    SSOT: stats.log (append-only)
    - TotalDocs: 커밋된 외부 문서 수
    - DF: 각 토큰이 등장한 문서 수(document frequency)
    """
    total_docs: int = 0
    df: dict[str, int] = field(default_factory=dict)

    def mass(self, token: str) -> float:
        """Mass(word)=ln(TotalDocs/(1+DF))"""
        td = self.total_docs
        dfi = self.df.get(token, 0)
        # TotalDocs==0이면 mass는 0으로 취급(아직 통계 없음)
        if td <= 0:
            return 0.0
        return math.log(td / (1.0 + dfi))

    def global_idf(self, tokens: Iterable[str]) -> float:
        """질문 토큰들의 mass 합 (결정론)"""
        return float(sum(self.mass(t) for t in tokens))


class StatsLog:
    """
    stats.log 포맷: JSONL (1줄 1레코드)
    레코드:
      {"t":"DOC_COMMIT","tokens":[...]}  # tokens는 문서 내 unique 토큰 목록(DF 증가 1회 보장)
    """
    def __init__(self, path: Path):
        self.path = Path(path)

    def append_doc_commit(self, tokens_unique: list[str]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        rec = {"t": "DOC_COMMIT", "tokens": tokens_unique}
        line = json.dumps(rec, ensure_ascii=False) + "\n"

        with open(self.path, "ab") as f:
            f.write(line.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())

    def replay(self) -> StatsStore:
        s = StatsStore()
        if not self.path.exists():
            return s

        # partial tail(깨진 마지막 줄) 무시: 마지막 JSON 파싱 실패는 무시하고 종료
        with open(self.path, "rb") as f:
            for raw in f:
                try:
                    rec = json.loads(raw.decode("utf-8"))
                except Exception:
                    break

                if rec.get("t") == "DOC_COMMIT":
                    toks = rec.get("tokens") or []
                    # TotalDocs는 커밋 1회당 +1
                    s.total_docs += 1
                    # DF는 해당 문서에서 한 번이라도 등장한 토큰만 +1
                    for t in toks:
                        s.df[t] = s.df.get(t, 0) + 1
        return s
