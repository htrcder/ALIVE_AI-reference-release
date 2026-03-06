See: Goal2_Addendum_Completeness_Lock.md
# 🔒 Goal2 Completeness Addendum
(Non-Destructive Supplement)

본 문서는 기존 Goal2 3개 문서를 수정하지 않고,
추구AI 요구사항 및 큰플렌 필수축과의 완전 정합을 보장하기 위한 보완 명세다.

이 문서는 기존 문서를 약화하거나 변경하지 않는다.
오직 누락 방지 및 해석 드리프트 차단 목적이다.

# 🌐 Web Ingest Layer (Deterministic External Acquisition)

목표:
외부 현실 자료를 수집하되,
SSOT 오염 없이 Claim 단위로 정제한다.


# Constitution Scope Rule
- L1: Full Constitution
- L2-L4: Determinism only
- L5: No hallucination
- L6: Suspend allowed, Abort only on SSOT violation


## 1.1 입력 소스

- URL
- RSS
- PDF
- Structured API
- Text Document

## 1.2 금지 규칙

- raw_html SSOT 저장 금지
- full_document_body SSOT 저장 금지
- 외부 blob 직접 저장 금지

SSOT에는 Claim + provenance + source_hash만 저장 가능

## 1.3 결정론 규칙

동일:
- URL 집합
- fetch 시각 범위
- parser 버전
- 정제 알고리즘

→ 동일 Claim 집합 생성 보장

불일치 시 Abort

## 1.4 Robots/권한 처리

- 접근 불가 시 graceful skip
- partial crawl 허용
- 차단은 기록하되 SSOT 오염 금지

# ⏸ Budget Overrun Handling

기존 Execution Semantics의 truncation은 단순 절단이다.
추가로 Suspend 개념을 도입한다.

## 2.1 조건

- node_limit 초과
- time_limit 초과
- memory_limit 초과

## 2.2 동작

- 현재 reasoning state snapshot 생성
- state를 ephemeral buffer에 저장
- SSOT 변경 금지
- User 응답은 현재까지 확보된 결정론 결과만 반환

## 2.3 Resume 규칙

- 동일 입력 + 동일 snapshot → 동일 재개 경로
- snapshot은 append-only 메타 로그로 관리 가능

## 2.4 Abort 조건

- replay 불일치
- hash mismatch
- validator 실패

Abort는 테스트 가능해야 한다.

# 🧮 Coordinate Semantic Bit Allocation

좌표는 단순 위치가 아니다.
의미 공간이다.

## 3.1 비트 분할 예시 (64-bit)

[ 16bit Domain ]
[ 16bit Category ]
[ 16bit Temporal Bucket ]
[ 16bit Entity Hash ]

구체 분할 비율은 구현 단계에서 고정.

## 3.2 충돌 정책

- 동일 semantic_signature → 동일 좌표
- 충돌 시 linear_probe + 결정론 seed

## 3.3 변경 금지

Logical coordinate는 생성 후 절대 변경 불가

# 🌐 Global Structural Recognition Output

Global View는 단순 스캔이 아니다.
패턴 인식 결과를 구조화해야 한다.

추가 산출물:

{
  "cluster_density_map": {...},
  "causal_chains": [...],
  "conflict_regions": [...],
  "dominant_themes": [...]
}

LLM에는 이 JSON만 전달 가능.
LLM은 수정 불가.

# 🧩 High Density Encoding Rule

Modulo 기반 저장은 다음 조건을 만족해야 한다.

1. encoding_fn(x) → deterministic
2. decode_fn(encoding_fn(x)) = x (lossless)
3. 충돌 시 secondary bucket 사용
4. SSOT에는 인코딩 메타 기록

복원 불가능한 인코딩 금지

# 🔁 Self-Reflex Termination Guarantee

재탐색 루프는 다음 조건 중 하나 충족 시 종료:

- max_depth 초과
- 정보 다양성 증가율 < epsilon
- 모순 감소율 < threshold
- 예산 초과

무한 재귀 금지

위 Addendum이 포함되면:

- 추구AI미의 기능 요구 누락 없음
- 큰플렌 필수축 10개 충족
- Goal1 불가침 유지
- 결정론 유지
- SSOT 오염 방지
- 자율 확장 가능

# 🧭 Epistemic Status Model (4-Level Lock)

모든 Claim은 반드시 다음 4단계 중 하나의 상태를 가진다:

1. Rumor
2. Unconfirmed
3. Fact
4. AbsoluteTruth

## 상태 전이 규칙

- 상태는 overwrite 금지
- 상태 변경은 append-only event로 기록
- 승격(Promotion) 조건:
  - 독립 출처 수 ≥ N
  - 충돌 해소 완료
  - 시간 검증 통과
- 강등(Demotion) 조건:
  - 신뢰 출처 철회
  - 반증 Claim 등장
  - 시간 만료

## 결정론 보장

동일 증거 집합 → 동일 상태 판정
확률적 승격 금지

# ⏳ Temporal Claim Validity Model

모든 Claim은 다음 필드를 가진다:

- t_observed
- t_valid_from
- t_valid_to
- t_recheck

## 변경 규칙

- 기존 Claim overwrite 금지
- 변경은 "StatusChangeEvent" 또는 "ValidityUpdateEvent"로 append
- 과거 시점 질의 시 해당 시점 기준 상태로 계산

## 자동 재검증

- t_recheck 도달 시 Farmer Queue에 자동 등록

# 🧠 Memory Partition Rules

SSOT는 다음 네 가지 타입으로 분리 저장된다:

1. external_claim
2. user_claim
3. ai_derived_claim
4. conversational_utterance

## 규칙

- conversational_utterance는 지식 Claim으로 승격 금지
- ai_derived_claim은 근거 Claim id를 반드시 참조
- user_claim은 별도 provenance flag 필요

# 🔍 Exploration Depth/Breadth Semantics

## Depth 정의
한 주제 내 재귀 탐색 횟수

## Breadth 정의
새로운 개념 노드 확장 수

## Stop Rule

다음 중 하나 충족 시 탐색 중단:

- depth > max_depth
- breadth 증가율 < epsilon
- 정보 다양성 증가 없음
- 모순 감소율 < threshold
- 예산 초과

## Backtrack

불필요 탐색 분기 발견 시
즉시 이전 교점으로 복귀

# 🗺 PNG Spatial Logic Model

## 좌표 의미

좌표는 단순 위치가 아니라 semantic signature다.

## Modulo Packing

encoding_fn(x) must be deterministic
decode_fn(encoding_fn(x)) = x

충돌 시 secondary bucket 사용

## Theme Orbit

테마는 함수 f(x) 형태로 표현 가능
예: y = x

## Autonomous Defrag Trigger

- PNG 파일 수 > threshold
- 밀도 불균형 발생
→ 재정렬 수행

논리 좌표는 변경 금지

# 🧮 MathLock Annex (Deterministic Definitions — Spec-Complete)
DEPRECATED (Replaced by Goal2_MathLock_Spec_V2.md)

목적:
- Cookbook/Impl/Code에 등장하는 모든 수학 심볼/상수/정규화/해시/직렬화 규격을 **해석 0**으로 잠근다.
- 본 Annex는 기존 문서 의미를 변경하지 않는다. (Non-Destructive Supplement)
- Annex에 정의되지 않은 심볼/상수/연산이 실행 경로에 등장하면 **ABORT** 한다.

## A. Canonical Text Normalization (NORM-V1)

**입력:** 임의의 UTF-8 텍스트(사용자/외부/시스템)

**출력:** 정규화된 UTF-8 bytes

규칙(정확히 고정):
1) Unicode Normalization: [REFERENCE_REQUIRED: NFC 또는 NFKC 중 1개를 고정]
2) Line Endings: 모든 CRLF/CR → LF로 변환
3) Whitespace folding: [REFERENCE_REQUIRED: 연속 공백/탭 처리 규칙 고정]
4) TAB 문자: [REFERENCE_REQUIRED: 금지(ABORT) 또는 공백 치환 중 1개 고정]
5) Zero-width / control chars: [REFERENCE_REQUIRED: 제거 규칙 고정]

산출:
- normalized_bytes = UTF-8(normalized_text)

## B. Hashing (HASH-V1)

`hash(theme)` 및 기타 모든 해시 기반 파생 값은 아래를 따른다.

1) algorithm: [REFERENCE_REQUIRED: sha256 등 1개 고정]
2) input: NORM-V1로 정규화된 bytes
3) output: digest bytes
4) integer projection: [REFERENCE_REQUIRED: lower_32bits / upper_32bits 등 규칙 고정]

## C. Scoring Primitives

### C1) complexity_score(question) (CS-V1)

- 입력: raw question text
- 처리: NORM-V1 → tokenization 규격(TOK-V1) → score 산출
- 출력: score ∈ [0,1]

정의:
- TOK-V1: [REFERENCE_REQUIRED: 토큰화 규칙 고정(공백 분리/형태소/문장부호 포함 여부)]
- CS-V1 formula: [REFERENCE_REQUIRED: 정확한 수식 + 클램프 규칙 + 상수(0.2/0.6/0.7 등) 고정]

### C2) divergence_score / weight (DS-V1)

- divergence_score는 탐색 폭주 및 모순 심화 정도를 나타내는 누적 스칼라 값.
- `divergence_score += weight` 의 weight는 반드시 DS-V1로 정의되어야 한다.

정의:
- DS-V1 weight formula: [REFERENCE_REQUIRED: 정확한 산출식 + 입력 변수 정의]

### C3) VoI / epsilon (VOI-V1)

- VoI(Value of Information)는 추가 탐색으로 얻는 정보의 증가량을 나타낸다.
- Stop Rule의 `ΔVoI < epsilon` 은 VOI-V1 정의를 따른다.

정의:
- VOI-V1 formula: [REFERENCE_REQUIRED: 정확한 수식 + 단위/스케일 고정]
- epsilon: [REFERENCE_REQUIRED: 고정 상수 값]

## D. Spatial / Orbit Constants (SPACE-V1)

Theme Orbit, tile, modulo packing 등에서 사용하는 모든 상수는 SPACE-V1로 잠근다.

필수 상수:
- TILE_WIDTH: [REFERENCE_REQUIRED]
- TILE_HEIGHT: [REFERENCE_REQUIRED]
- Max_Orbits: [REFERENCE_REQUIRED]
- Orbit_Height: [REFERENCE_REQUIRED]
- Overflow policy: [REFERENCE_REQUIRED: clamp/modulo/secondary bucket 등 고정]

## E. Temporal Decay / Lambda Table (DECAY-V1)

- decay 함수와 테마별 λ 매핑은 DECAY-V1로 잠근다.

정의:
- decay(t, λ): [REFERENCE_REQUIRED: 정확한 수식 고정]
- lambda_table: [REFERENCE_REQUIRED: 테마→λ 고정표]
- non_volatile 판정 규칙: [REFERENCE_REQUIRED]

## F. Reflex Confidence (REFLEX-V1)

- `confidence ≥ 0.99` 조건에 사용되는 confidence는 REFLEX-V1로 정의되어야 한다.

정의:
- confidence formula: [REFERENCE_REQUIRED: 정확한 산출식]
- threshold: 0.99 (고정) 또는 [REFERENCE_REQUIRED: 변경 필요 시 값 고정]

## G. Abort Conditions (MATHLOCK-ABORT)

아래 중 하나라도 발생하면 즉시 ABORT:
1) Cookbook/Impl/Code 실행 경로에서 Annex에 정의되지 않은 심볼/상수/알고리즘을 사용
2) NORM-V1/TOK-V1 규격 위반
3) HASH-V1 결과가 플랫폼/환경에 따라 달라짐이 관측됨
4) Golden Vector Gate 불일치


## 🔗 Gate Binding

본 Annex는 Gate M1 (no_undefined_symbols)에 의해
강제 집행된다.

Annex에 정의되지 않은 심볼/상수/연산이
문서 또는 코드에 등장할 경우,
Gate M1에서 즉시 FAIL 처리된다.

따라서 Annex는 선언 문서가 아니라
실행 강제 문서로 간주한다.


# ✅ MathLock Spec V2 Binding (Resolved)

본 Addendum 내 `🧮 MathLock Annex` 섹션의 `[REFERENCE_REQUIRED]` 플레이스홀더는
**실행/구현 단계에서 해석 여지 0을 보장하기 위해** 아래 SSOT로 *완전 대체(binding)* 된다.

- SSOT: `Goal2_MathLock_Spec_V2.md`

규칙:
- Cookbook/Impl/Code에서 사용하는 수학 심볼/상수/정규화/해시/직렬화 규격은
  **반드시 Annex V1을 따른다.**
- Annex V1에 정의되지 않은 심볼/상수/알고리즘이 실행 경로에 등장하면 **즉시 ABORT**.

