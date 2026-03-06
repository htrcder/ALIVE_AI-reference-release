from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.phase8.translator import StrictTranslator

import os

from typing import Callable, Optional
from src.goal2.scoring import Evidence  # type: ignore

from src.goal2.from_exportv5 import claims_from_exportv5

from src.goal2.engine.goal2_entry import select_claim, Goal2EngineConfig
from src.goal2.claim_schema import ClaimPayload


@dataclass(frozen=True)
class AskResult:
    status: str  # "OK" | "UNKNOWN"
    answer: str


class ReasonerAdapter:
    """
    Phase8 Step1: Kernel이 호출할 '공식 접점'
    - 외부 저장/SSOT 변경 없음
    - 기본 구현은 placeholder (기존 Kernel과 동일한 OK:echo)

    (확장) Goal2 엔진 훅:
    - 기본 OFF (silent behavior change 방지)
    - ON일 때만, caller가 claims를 넘겨주면 selection 실행
    """

    def __init__(
        self,
        fn: Optional[Callable[[str], AskResult]] = None,
        translator: "StrictTranslator" | None = None,
        reasoner_fn: Optional[Callable[[str], str]] = None,
        *,
        goal2_cfg: Goal2EngineConfig | None = None,  # NEW
    ) -> None:
        self._fn = fn
        self._translator = translator
        self._reasoner_fn = reasoner_fn
        self._goal2_cfg = goal2_cfg or Goal2EngineConfig(use_mathlock=False)  # default OFF

    def ask(self, question: str) -> AskResult:
        if self._fn is not None:
            return self._fn(question)

        if self._reasoner_fn is not None:
            try:
                out = self._reasoner_fn(question)
                return AskResult(status="OK", answer=out)
            except Exception:
                return AskResult(status="UNKNOWN", answer="UNKNOWN")

        if self._translator is not None:
            # 기본 OFF: 기존 translator 경로 그대로 (phase8_gate 유지)
            if os.getenv("ALIVE_GOAL2_SELECT", "0") != "1":
                return self._translator.translate()

            # 옵션 ON: question -> ExportV5 -> claims -> Goal2 selection
            from src.phase8.translator import make_exportv5_for_question
            exportv5 = make_exportv5_for_question(question)

            # 결정론: 기본 0 (필요하면 고정값 env로만)
            as_of = int(os.getenv("ALIVE_GOAL2_ASOF", "0"))
            answer = self.select_goal2_from_exportv5(exportv5, as_of_unix=as_of)
            return AskResult(status="OK", answer=answer)

    # NEW: Goal2 selection entry (호출하는 쪽이 claims를 만들어서 넣어줘야 함)
    def select_goal2_claim(self, claims: list[ClaimPayload], *, as_of_unix: int) -> str:
        r = select_claim(claims, as_of_unix=as_of_unix, cfg=self._goal2_cfg)
        if r.status == "OK" and r.selected_claim_id:
            return f"OK:selected:{r.selected_claim_id};confidence={r.confidence}"
        if r.status == "CONFLICT":
            return f"UNKNOWN:CONFLICT;confidence={r.confidence}"
        return f"UNKNOWN;confidence={r.confidence}"

    def select_goal2_claim(
        self,
        claims: list[ClaimPayload],
        *,
        as_of_unix: int,
        evidence_provider: Optional[Callable[[list[ClaimPayload], int], dict[str, tuple[Evidence, ...]]]] = None,
    ) -> str:
        if evidence_provider is None:
            r = select_claim(claims, as_of_unix=as_of_unix, cfg=self._goal2_cfg)
        else:
            r = select_claim(
                claims,
                as_of_unix=as_of_unix,
                cfg=self._goal2_cfg,
                evidence_provider=evidence_provider,
            )

        if r.status == "OK" and r.selected_claim_id:
            return f"OK:selected:{r.selected_claim_id};confidence={r.confidence}"
        if r.status == "CONFLICT":
            return f"UNKNOWN:CONFLICT;confidence={r.confidence}"
        return f"UNKNOWN;confidence={r.confidence}"
    
    def select_goal2_from_exportv5(
        self,
        exportv5: dict,
        *,
        as_of_unix: int,
        evidence_provider=None,
    ) -> str:
        claims = claims_from_exportv5(exportv5)
        return self.select_goal2_claim(
            claims, as_of_unix=as_of_unix, evidence_provider=evidence_provider
        )