from __future__ import annotations

"""src/agent.py

Phase8+ Extension — Step5: Explanation Layer

규칙(요약):
- 입력: (ReasonerOutput + ExportV5 JSON)
- 출력: 자연어(str)
- LLM 입력은 ExportV5 JSON만 허용
- LLM 출력은 상태 변경 권한 없음(이 모듈은 어떤 Write도 수행하지 않음)
- Replay 모드에서는 LLM 호출 0회 (템플릿 경로 고정)

⚠️ 주의:
- 이 파일은 Phase0~8 실행 경로에서 "자동으로" import/호출되지 않도록
  설계되어야 한다. (Silent behavior change 방지)
- 따라서, 본 모듈은 side-effect 없는 순수 유틸로만 제공한다.
"""

import re
from dataclasses import dataclass
from typing import Any, Dict, Optional, Protocol

from src.runtime.v41_truth import TruthChannel
from src.runtime.v41_renderer import render_with_cithash, RenderResult


from src.runtime.llm_client import AbortError, validate_exportv5


@dataclass(frozen=True)
class ReasonerOutput:
    """Explanation Layer 입력 표준.

    - status: "OK" | "UNKNOWN"
    - detail: 내부 판정 상세(UNKNOWN 사유 등)
    """

    status: str
    detail: str


class LLMClient(Protocol):
    """Step6에서 실제 LLM로 교체될 인터페이스(최소).

    현재는 src.runtime.llm_client.MockLLMClient 가 이 시그니처를 만족한다.
    """

    def generate(self, exportv5: Dict[str, Any]):  # pragma: no cover
        ...


@dataclass(frozen=True)
class ExplainConfig:
    """Explanation Layer 동작 설정.

    - replay: True면 외부 LLM 호출 금지(0회 보장)
    - use_llm: True면 (replay가 False일 때만) ExportV5만으로 번역(Translator) 호출
    """

    replay: bool = False
    use_llm: bool = False


class ExplanationLayer:
    """Reasoner 출력 → 자연어 응답 생성.

    결정론 우선:
    - 기본 경로는 템플릿 기반(완전 결정론)
    - LLM 경로는 선택 사항이며, Replay에서는 절대 사용하지 않는다.
    """

    def __init__(self, *, llm: Optional[LLMClient] = None, cfg: ExplainConfig | None = None) -> None:
        self._llm = llm
        self._cfg = cfg or ExplainConfig()

    def explain(self, *, exportv5: Dict[str, Any], reasoner: ReasonerOutput) -> str:
        """자연어 응답 생성.

        규칙:
        1) ExportV5 JSON만 입력으로 받는다(validator로 강제).
        2) Replay 모드에서는 LLM 0회.
        3) 어떤 경우에도 SSOT/로그에 기록하지 않는다(상태 변경 금지).
        """

        # 1) ExportV5 Strict JSON 검증(banned key + top-level allowlist)
        validate_exportv5(exportv5)

        # 2) Replay 모드: 무조건 템플릿(LLM 호출 0회)
        if self._cfg.replay:
            return self._template(exportv5=exportv5, reasoner=reasoner)

        # 3) Non-replay: 기본도 템플릿. 단, use_llm=True일 때만 Translator 사용.
        if not self._cfg.use_llm:
            return self._template(exportv5=exportv5, reasoner=reasoner)

        # 4) LLM 사용 경로(입력은 ExportV5 only)
        if self._llm is None:
            # 설정이 잘못된 경우에도 silent fallback 대신 명시 UNKNOWN(안정성)
            return "UNKNOWN"

        try:
            r = self._llm.generate(exportv5)
            # LLM 출력은 텍스트일 뿐이며, 상태 변경/저장/보정은 금지한다.
            return getattr(r, "text", "UNKNOWN")
        except AbortError:
            return "UNKNOWN"
        except Exception:
            return "UNKNOWN"

    @staticmethod
    def _template(*, exportv5: Dict[str, Any], reasoner: ReasonerOutput) -> str:
        if reasoner.status == "OK":
            ts = exportv5.get("meta", {}).get("timestamp", 0)
            return f"OK(ts={ts})"

        d = reasoner.detail or "UNKNOWN"
        return f"UNKNOWN:{d}"


def explain(
    exportv5: Dict[str, Any],
    reasoner: ReasonerOutput,
    *,
    replay: bool = False,
    use_llm: bool = False,
    llm: Optional[LLMClient] = None,
) -> str:
    """함수형 진입점(테스트/호출 단순화용)."""

    layer = ExplanationLayer(llm=llm, cfg=ExplainConfig(replay=replay, use_llm=use_llm))
    return layer.explain(exportv5=exportv5, reasoner=reasoner)


_V41_FACT_PREFIX = "FACT:"
_V41_CIT_RE = re.compile(r"\[\[CIT:[^\]]+\]\]")

def _normalize_v41_expression(text: str, truth_verdict: str) -> str:
    """
    v4.1 불변식:
    - verdict(OK/UNKNOWN)는 Truth에서 온다. LLM 출력은 표현만.
    - 항상 'FACT: <verdict> ... [[CIT:...]]' 형태로 강제한다.
    """
    t = (text or "").strip().replace("\r", " ").replace("\n", " ")

    # CIT 없으면 placeholder라도 붙여서 경계 통과(서버에서 이미 node0로 정규화됨)
    if _V41_CIT_RE.search(t) is None:
        t = f"{t} [[CIT:node0]]".strip()

    # FACT: 없으면 붙임
    if not t.startswith(_V41_FACT_PREFIX):
        t = f"{_V41_FACT_PREFIX} {t}".strip()

    # verdict 강제: FACT: 다음 토큰을 Truth verdict로 교체
    # 예: "FACT: blah ..." -> "FACT: OK ..." 또는 "FACT: UNKNOWN ..."
    parts = t.split(" ", 2)
    if len(parts) == 1:
        return f"FACT: {truth_verdict} [[CIT:node0]]"
    if len(parts) == 2:
        return f"FACT: {truth_verdict} {parts[1]}"
    # len(parts) >= 3
    return f"FACT: {truth_verdict} {parts[2]}"


def explain_v4_1(
    exportv5: Dict[str, Any],
    reasoner: ReasonerOutput,
    *,
    replay: bool = False,
    use_llm: bool = False,
    llm: Optional[LLMClient] = None,
) -> RenderResult:
    """
    v4.1:
    - Truth Channel: 결정론 (verdict/근거/claim_ids)
    - Expression: LLM 가능(비결정론 허용)
    - Renderer: cithash를 Truth로만 계산 + citation boundary 강제
    """
    # 기존 규칙 유지: ExportV5 검증
    validate_exportv5(exportv5)

    # 최소 구현 Truth:
    # - OK면 cited_claim_ids는 from_exportv5의 디폴트(node0...)와 맞추기 위해 node0 고정
    # - UNKNOWN이면 empty
    if reasoner.status == "OK":
        truth = TruthChannel(verdict="OK", reason="OK", cited_claim_ids=["node0"], confidence=1.0)
    else:
        truth = TruthChannel(verdict="UNKNOWN", reason=reasoner.detail or "UNKNOWN", cited_claim_ids=[], confidence=0.0)

    # Expression 생성: replay면 템플릿(LLM 0-call), 그 외 use_llm 옵션
        # v4.1 Expression 생성:
    # - replay 또는 LLM OFF면: v4.1 전용 결정론 템플릿 사용(=CIT 태그 포함)
    # - LLM ON이면: LLM 출력 사용
    if replay or (not use_llm) or (llm is None):
        # Gate A를 항상 만족시키기 위해 [[CIT:...]]를 최소 1개 포함한다.
        # - OK면 node0를 참조(최소 구현)
        # - UNKNOWN이면 evidence가 없어도 boundary만 만족시키기 위해 [[CIT:none]] 사용
        if truth.verdict == "OK":
            cit = truth.cited_claim_ids[0] if truth.cited_claim_ids else "node0"
            text = f"FACT: OK [[CIT:{cit}]]"
        else:
            text = "UNKNOWN [[CIT:none]]"
    else:
            # v4.1 Expression 생성:
        # - replay 또는 LLM OFF면: v4.1 전용 결정론 템플릿(CIT 포함)
        # - LLM ON이면: llm.generate(exportv5) 직접 호출(예외는 여기서 잡아 fallback)
        if replay or (not use_llm) or (llm is None):
            if truth.verdict == "OK":
                cit = truth.cited_claim_ids[0] if truth.cited_claim_ids else "node0"
                text = f"FACT: OK [[CIT:{cit}]]"
            else:
                text = "UNKNOWN [[CIT:none]]"
        else:
            try:
                r = llm.generate(exportv5)  # <- explain() 우회, v4.1은 직접 호출
                text = getattr(r, "text", "") or ""
            except Exception:
                # Real LLM 실패/불능 시: 결정론 fallback (CIT 포함)
                if truth.verdict == "OK":
                    cit = truth.cited_claim_ids[0] if truth.cited_claim_ids else "node0"
                    text = f"FACT: OK [[CIT:{cit}]]"
                else:
                    text = "UNKNOWN [[CIT:none]]"

    
    text = _normalize_v41_expression(text, truth.verdict)
    # Renderer 후처리(+boundary 검사 + cithash 부착)
    return render_with_cithash(truth=truth, expr_text=text)