# 04) Self‑Question + Recheck Strategy Spec (V4 Addendum)

목표: 자가 질문/재탐색이 “형식적 루프”가 아니라,
**정보 공백을 줄이고 DISPUTED를 해소**하는 방향으로 수렴하도록 고정한다.

## 0) 입력/출력
입력: query plan + 현재 EvidenceGraph snapshot
출력:
- self_questions: array[QuestionTask]
- recheck_tasks: array[IngestTask]
- stop_reason: enum

## 1) QuestionTask 규격
Strict JSON:
- qid
- goal: gap_fill | conflict_resolve | freshness_update
- target_claim_key (optional)
- query_text
- required_source_tiers: array[A|B|C|D]
- budget_hint: {max_fetch:int, max_sources:int, max_tokens:int}

## 2) Gap detection(결정론)
다음 중 하나면 “gap”으로 분류:
- answer requires VERIFIED but only PROVISIONAL/RUMOR available
- min_citations rule 미충족
- DISPUTED 존재
- freshness_window 위반

gap 종류별로 질문 템플릿은 bindings에 의해 고정된 템플릿을 사용한다.

## 3) Recheck schedule(결정론)
- DISPUTED claim: base_interval_disputed
- VERIFIED claim: base_interval_verified * volatility_multiplier
- PROVISIONAL: base_interval_provisional
모든 상수는 bindings.

## 4) Stop conditions(반드시 구현)
- BUDGET_EXHAUSTED
- NO_NEW_EVIDENCE
- CONVERGED (score delta < epsilon for N cycles)
- SAFETY_ABORT (robots/captcha 등)
- OK (criteria met)

## 5) Gates
- G_SQ_00_TEMPLATE: 템플릿 고정(동일 입력 동일 질문)
- G_SQ_10_BUDGET: 예산 초과 금지
- G_SQ_20_CONVERGE: 수렴 조건 결정론
- G_SQ_30_NO_SPIN: 동일 gap에서 무한 루프 금지(최대 cycles)
