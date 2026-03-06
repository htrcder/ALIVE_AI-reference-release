# 03) Epistemic Promotion Policy (RUMOR→VERIFIED) (V4 Addendum)

목표: 루머/불확실/상충을 “그럴듯한 서술”이 아니라,
**결정론적 점수 + 임계치 + 시간축 규칙**으로 판결한다.

## 0) 용어/상태
상태: RUMOR | PROVISIONAL | VERIFIED | DISPUTED
- VERIFIED는 “현재 as_of 기준으로 반박 가능한 근거가 없고, 최소 조건을 만족”할 때만 가능
- DISPUTED는 “동일 ClaimKey에 대해 상충 근거가 공존”할 때

## 1) ClaimKey(동일성) 규격
ClaimKey는 아래 정규화 후 해시:
- subject_norm + predicate_norm + object_norm + unit_norm + time_scope_norm
정규화 규칙은 Goal2 MathLock Spec(V2)이 우선.

## 2) Source Reliability Map (bindings)


> **LOCK NOTE:** All constants (tier weights, type multipliers, time_decay, thresholds) are SSOT in `Goal2_MathLock_Spec_V2.md` (§3–§5).
소스 신뢰도는 bindings에 의해 고정되어야 한다.
- domain/org → reliability_tier (A/B/C/D)
- tier별 base_weight는 bindings 상수
Gate: 동일 bindings_hash에서 tier mapping이 변하면 ABORT.

## 3) Promotion Rule (결정론)
입력: ClaimKey에 대한 EvidenceSet
각 Evidence는:
- source_tier
- evidence_type: primary | secondary | statement | aggregation
- published_at
- retrieval_at
- supports: +1 / -1

### 3.1 Score
score = Σ (base_weight(tier) * type_multiplier * time_decay) * supports
- time_decay는 as_of 기준으로 결정론적
- type_multiplier는 bindings 상수

### 3.2 Thresholds
- VERIFIED: score ≥ T_verified AND (min_independent_sources ≥ 2) AND (no_active_conflict)
- PROVISIONAL: score ≥ T_provisional
- RUMOR: else
- DISPUTED: active_conflict = true AND abs(score) < T_dispute_resolve

### 3.3 Active conflict 정의
- 동일 ClaimKey에 대해 supports +1과 -1 evidence가 모두 존재
- 최신 evidence(최근 published_at)들에서 상충이 유지되면 active_conflict=true

## 4) 시간축(변화) 규칙
- Claim에 time_scope가 있는 경우(예: “2023년 기준”)는,
  - as_of가 범위를 벗어나면 VERIFIED를 유지하지 않는다(최대 PROVISIONAL)
- “현재”를 의미하는 Claim은 반드시 published_at이 freshness_window 내여야 VERIFIED 가능

freshness_window는 bindings 상수.

## 5) Gates
- G_EPI_00_CLAIMKEY: ClaimKey golden vectors
- G_EPI_10_SCORE: score 계산 결정론
- G_EPI_20_THRESH: 임계치 판정 결정론
- G_EPI_30_TIME: as_of 변화 시 상태 전이 규칙
- G_EPI_40_CONFLICT: DISPUTED 판정/해소 규칙
