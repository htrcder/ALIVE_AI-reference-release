# 05) Runtime Observability + Speed Layer Spec (V4 Addendum)

목표: 실사용에서 “빠르고, 장애에 강하고, 재현 가능하며, 설명(trace)이 가능한” 운영층을 고정한다.

## 0) 관측(Observability) 원칙
- 모든 답변은 trace_id를 가진다.
- trace는 “설명 텍스트”가 아니라 **strict-json ids + 이벤트 타임라인**이다.
- trace는 SSOT가 아니라 runtime artifact이며, 필요 시 폐기 가능.

## 1) Trace schema
`artifacts/runtime/trace/{trace_id}.json`
Strict JSON:
- trace_id
- as_of_utc
- inputs: {question_hash, bindings_hash, budgets}
- steps: array[{ts, stage, status, ids}]  # stage: PLAN/FETCH/CLAIMIZE/SSOT/REASON/ANSWER
- cited_claim_ids
- status_code

## 2) Speed layer(캐시) 규격
- 캐시는 SSOT가 아니다. 충돌 시 폐기 후 재구축 가능.
- 키: (question_hash, as_of_bucket, bindings_hash, profile_id)
- as_of_bucket은 결정론적으로 round (예: 10분 단위) — profile로 고정.
- 캐시 hit 시에도 trace는 생성되어야 하며, stage=CACHE로 기록.

## 3) 장애/Degraded 모드
- 네트워크 실패가 연속 N회 발생하면 RATE_LIMITED/FETCH_FAILED로 종료하며, OK로 가장 금지.
- SSOT write 실패 시 SSOT_WRITE_FAILED로 종료하며, 부분 기록 금지(safe-write 준수).
- replay mismatch 발견 시 즉시 REPLAY_MISMATCH + ABORT.

## 4) Gates
- G_RUN_00_TRACE_SHAPE: trace schema 검증
- G_RUN_10_CACHE_KEY: 캐시 키 결정론
- G_RUN_20_DEGRADED: 실패 전이 규칙
- G_RUN_30_REPLAY: replay 동일성(Goal1 invariants)
