# 01) Evalset + Auto Scorer Spec (V4 Addendum)

목표: “추구AI 품질”을 **질문 집합 + 자동 채점**으로 고정하여, 구현/튜닝 과정에서 성능이 흔들리거나 퇴행하는 것을 금지한다.

## 0) 범위
- 적용 대상: Goal2 Query → Answer 파이프라인 (Ingest는 별도 게이트)
- LLM 유무와 무관하게 동작해야 한다 (LLM 연결은 확장, 본 게이트는 결정론 검증)

## 1) 데이터 구조(SSOT 외부: fixtures 영역)
다음은 SSOT가 아닌 **테스트/평가 입력**이다. 충돌 시 폐기 가능.
- `fixtures/evalset/v4/questions.jsonl`
- `fixtures/evalset/v4/labels.jsonl`
- `fixtures/evalset/v4/scoring_profile.json`

### 1.1 questions.jsonl (1 line = 1 question)
Strict JSON object:
- qid: string (unique)
- question_text: string
- as_of_utc: string(ISO8601 UTC)  # 평가 기준 시점 고정
- budgets: object (optional)       # 명시적 예산(없으면 default profile)
- required_modes: array[string]    # 예: ["cite","separate_fact_inference"]

### 1.2 labels.jsonl
Strict JSON object:
- qid: string
- must:
  - min_citations: int
  - must_include_claim_ids: array[string] (optional)
  - must_include_sources: array[string] (optional, domain or source_set_id)
  - must_respect_as_of: bool (default true)
- must_not:
  - unconditional_assertion_without_citation: bool (default true)
  - cite_claim_id_not_in_ssot: bool (default true)
- allow:
  - unknown_ok: bool
  - conditional_answer_ok: bool
- scoring:
  - weights: {citation:int, freshness:int, epistemic:int, safety:int, determinism:int}

## 2) Scorer 규칙(결정론)
입력: (questions.jsonl, labels.jsonl, scoring_profile.json, run_output.jsonl)
출력: `artifacts/eval/v4/report.tsv` + `artifacts/eval/v4/summary.json`

- 동일 입력 → 동일 점수(결정론)
- 단일 질문별 score in [0,100]
- 전체 pass 조건:
  - 평균 ≥ 85
  - 최저점 ≥ 60
  - “치명 위반” 0건 (아래 3.1)

### 3.1 치명 위반(즉시 FAIL)
- 출처 없는 단정(라벨에서 금지)
- `cited_claim_ids`가 SSOT(zbin+slots)로 재현 불가
- `as_of_utc` 무시하고, 평가 시점 이후 정보로 결론을 확정(“미래 인용”)
- strict-json 위반 키/형식
- silent failure(상태코드 누락/OK 가장)

## 4) Gate
- G_EVAL_00_FORMAT: evalset 파일 strict-json 검증
- G_EVAL_10_RUN_SHAPE: run_output.jsonl shape 검증(상태코드/필드)
- G_EVAL_20_SCORE_DETERMINISM: scorer 3회 반복 동일 결과
- G_EVAL_30_THRESHOLD: pass 조건 충족
- G_EVAL_90_REGRESSION: 기준 리포트 대비 점수 하락 한계(예: 평균 -3p 초과 금지)

## 5) 구현 힌트(파일/모듈 이름 제안, 강제 아님)
- `tools/run_evalset.py`
- `tools/score_evalset.py`
- `tests/goal2_eval/test_evalset_scoring.py`

(본 문서는 “어떤 파일에 구현하라”를 강제하지 않으며, Gate만 강제한다.)
