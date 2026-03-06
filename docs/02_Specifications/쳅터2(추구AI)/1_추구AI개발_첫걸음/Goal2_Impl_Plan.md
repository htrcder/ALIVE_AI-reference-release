# Goal2_Impl_Plan — 실행 순서(개발자가 지금 무엇을 해야 하는지)

Goal2 구현은 Goal1 위에 **비파괴적으로 추가**한다.
Goal1 테스트/게이트(Phase8 포함)는 **항상 유지**되어야 한다.

---

## Step 0) Preflight (변경 전)
1. `pytest -q`
2. `python -m tools.phase8_gate`
3. `python -m tools.phase8_gate | Tee-Object ...` (기존 로그 유지)

PASS가 아닌 상태에서 Goal2 작업 시작 금지.

---

## Step 1) 문서/게이트부터 “해석 0” 고정
1. `Goal2_TechSpec.md`를 기준으로, placeholder 문서 제거(본 zip에서 완료)
2. `Goal2_Gates.md`에 “최소 12개 Gate”를 **구체 조건/입출력/FAIL 기준**으로 작성(본 zip에서 완료)
3. Gate M1(no_undefined_symbols)로 “미정의 상수/심볼/알고리즘”을 차단

---

## Step 2) Goal2 모듈 껍데기 추가 (동작 없음)
1. `src/goal2/` 디렉터리 생성
2. `validate_goal2_write()` 구현(FAIL 시 AbortError)
3. 아직 fetch/parse/engine는 빈 함수로 두되, **import만 추가**하고 Goal1 경로는 건드리지 않는다.

이 단계에서 `pytest -q` + phase8_gate는 그대로 PASS여야 한다.

---

## Step 3) L1~L2 (Deterministic ingest) “스킵 가능”으로 먼저 구현
1. URL/PDF/API 실제 fetch는 뒤로 미루고,
2. “입력(segments) → ClaimDraft[]” 변환만 먼저 구현
3. ClaimPayload size cap + banned-key 차단 통과

---

## Step 4) L3 Commit (Goal1 SSOT에 append)
1. Goal1Paths를 사용해 zbin/slots에 append하는 “wrapper”를 작성
2. Safe-Write Protocol 준수(Write→fsync→rename→dir_fsync)
3. replay 불일치 시 Abort

---

## Step 5) L4 Engine 연결 (Reasoner 우선)
1. Goal1 ExportV5 생성 파이프라인을 호출
2. Reasoner 결과를 EngineResult로 래핑
3. 근거 없으면 UNKNOWN 반환(Abort 금지)

---

## Step 6) L5 답변 계층 (No-Write)
1. EngineResult → 사용자 답변(요약)
2. SSOT write 금지

---

## Step 7) L6 Scheduler/Suspend
1. budget overrun → Suspend
2. resume 후 동일 결과 확인

---

## Step 8) Goal2 Gate 전체 추가/통과
- `Goal2_Gates.md`의 Gate를 pytest로 구현
- 기존 Gate 유지 + Goal2 Gate 추가만 허용
