# Goal2_TechSpec (L1~L6) — 실행 가능한 기술명세서 (해석 0)

본 문서는 Goal2(추구AI)의 “레이어별 기술명세”를 **실행 가능한 수준**으로 고정한다.
- Goal1(현재 코드/문서) **불변식/SSOT/Strict JSON**을 절대 침범하지 않는다.
- Goal2는 **Goal1 위에 얹히는 확장 레이어**이며, Goal1의 동작/테스트는 **변경 금지**.

---

## 0. Authority & Scope Lock

### 0.1 권위 우선순위
1) 헌법(제1~3)  
2) 정리된 개론  
3) Goal1 기술명세서/세부정보/게이트 (현재 repo 기준)  
4) 본 Goal2 SSOT 문서군 (아래 참조)

충돌 발견 시: **AMBIGUOUS_SPEC**로 STOP. (추론/보정 금지)

### 0.2 Goal2 SSOT 문서군
- `Goal2_Full_Function_List_215_Merged.md`
- `Goal2_Spec_Locked.md`
- `Goal2_Execution_Semantics_Lock.md`
- `Goal2_Addendum_Completeness_Lock.md`
- `Goal2_Gates.md`

`정리문서.md`는 **Navigation-only**이며 SSOT 아님.

---

## 1. Goal1 Invariants (Goal2가 절대 침범하면 안 됨)

### 1.1 SSOT (Goal1Paths 고정)
- Payload SSOT: `artifacts/goal1/zshard_goal1.zbin`
- History SSOT (replay index): `artifacts/goal1/slots_goal1.log`
- Dialogue event log: `artifacts/goal1/turns_goal1.log` (NOT knowledge SSOT)

### 1.2 Append-only / Replay / 좌표 불변
- Append-only 원칙 유지 (삭제/덮어쓰기 금지)
- 동일 `slots.log` + 동일 입력 → 동일 출력 (결정론 Replay)
- Logical Coordinate(x,y): 생성 후 **절대 변경 금지**

### 1.3 Strict JSON (ExportV5)
Goal2가 LLM(또는 그 대체)에게 요청하는 구조는 **반드시 ExportV5**를 따른다.
- 최상위 키는 정확히 `{ "meta", "nodes", "edges" }`
- 금지 키(banned): `question/raw/snippet/html/text/body/content/evidence/transcript/prompt` 포함 시 Abort
- meta 키는 정확히 `{ "timestamp", "shard_origin", "search_depth" }`
(세부는 Goal1 `validate_exportv5()` 구현을 SSOT로 간주)

---

## 2. Layer L1 — External Acquisition (Web/PDF/API) [결정론 수집]

### 2.1 입력
- URL list / RSS list / PDF 파일 / API endpoint+params / plain text document

### 2.2 출력 (SSOT write 전 단계 산출물)
- `SourceArtifact` (cache 가능, SSOT 아님)
  - `source_id`, `source_type`, `fetch_params`, `fetched_at_bucket`, `raw_bytes_hash`
- `ParsedCandidate` (cache 가능, SSOT 아님)
  - `parser_id`, `parser_version`, `segments[]` (short text only; size cap)

### 2.3 불변식
- 동일 (source set + fetch bucket + parser version + normalization algo) → 동일 `ParsedCandidate` 집합
- 접근 불가/차단 시: **graceful skip** (SSOT 오염 금지)

### 2.4 금지사항
- raw_html / full_document_body / 외부 blob을 **SSOT에 직접 저장 금지**
- 원문 전문/HTML은 cache에만 둘 수 있으며, SSOT에는 **Claim만** 저장
- 예외(허용): 시스템이 생성한 최종 답변/설명 텍스트는 결정론 replay를 위해 zbin payload로 저장될 수 있다(단, 외부 원문 전문을 포함하지 말 것).

### 2.5 Abort 조건
- 결정론 불일치(동일 입력인데 ParsedCandidate 집합 달라짐) → Abort
- SSOT write validator 위반 → Abort

---

## 3. Layer L2 — Claim Extraction & Provenance (정제)

### 3.1 입력
- `ParsedCandidate.segments[]`

### 3.2 출력 (SSOT write 후보)
- `ClaimDraft[]`:
  - `claim_text` (짧은 문장; size cap)
  - `provenance`: `source_id`, `raw_bytes_hash`, `segment_hash`, `parser_id@version`
  - `time`: `event_time`(optional), `observed_bucket`(required)
  - `confidence`: `{fact|rumor|uncertain}`

### 3.3 불변식
- 동일 segment_hash → 동일 ClaimDraft set (순서 포함)

### 3.4 금지사항
- ClaimDraft에 “원문 덩어리” 삽입 금지
- ClaimDraft에 금지 키 문자열 필드 삽입 금지 (ExportV5 banned-key 수준 동일 적용)

### 3.5 Abort 조건
- 단일 ClaimDraft 직렬화 크기 > `MAX_CLAIM_BYTES` → Reject(Abort 아님)  
  (Reject는 “스킵”이며, 시스템 무결성 위반이 아님)
- SSOT write validator 위반 → Abort

---

## 4. Layer L3 — SSOT Commit (Append-only)

### 4.1 입력
- `ClaimDraft[]` + Goal1 ExportV5(필요 시)

### 4.2 출력
- `zshard_goal1.zbin`에 payload append
- `slots_goal1.log`에 offset append
- (선택) `turns_goal1.log`에 대화 이벤트 append

### 4.3 불변식
- Safe-Write Protocol: Write → fsync → rename → dir_fsync
- Tombstone(0x00)과 Null(Eviction) 구분
- A-Channel(Trust+FLAG) 규격 유지 (Goal1 헌법 규정 준수)

### 4.4 금지사항
- 기존 레코드 overwrite 금지
- VirtualEdge 저장 금지(Goal1 정책 유지)

### 4.5 Abort 조건
- replay 불일치 → Abort
- append-only 위반 시도 → Abort

---

## 5. Layer L4 — Search/Intersect/Engine (추구AI의 “교점 탐색”)

### 5.1 입력
- 사용자 질문(자연어) → (Goal1 파이프라인) → ExportV5
- 필요 시 L1~L3에서 누적된 Claim graph

### 5.2 출력
- `EngineResult`:
  - `route` (nodes/edges path)
  - `intersection_report`
  - `answer_facts[]` (Claim refs only; raw text no)
  - `status`: OK / UNKNOWN / ABORT

### 5.3 불변식
- Reasoner는 Goal1 규격을 우선 사용 (동일 입력 동일 출력)
- “없는 근거 생성” 금지: 근거 없음 → UNKNOWN 반환

### 5.4 Abort 조건
- 좌표 미존재/경로 미존재는 Abort가 아니라 **UNKNOWN** (Goal1과 동일)

---

## 6. Layer L5 — Dialogue (User-facing Answer) [No-Write]

### 6.1 입력
- `EngineResult` + (선택) minimal evidence list (Claim refs)

### 6.2 출력
- 자연어 답변(사용자에게만 출력)
- **SSOT write 금지** (LLM/대화 계층은 write 권한 없음)

### 6.3 금지사항
- LLM이 SSOT payload를 직접 생성/수정하는 행위 금지
- “원문 전문”을 답변에 붙여넣기 금지 (요약/claim 기반만)

---

## 7. Layer L6 — Scheduler / Budget / Suspend

### 7.1 입력
- event queue: user query / goal scan / maintenance

### 7.2 출력
- 실행 계획(순서), suspend/resume 스냅샷, budget 상태

### 7.3 불변식
- Resource contention → Suspend
- Hard cap 초과/헌법 위반 → Abort
- Suspend/Resume 후 replay 결과 동일

---

## 8. Gate Map
필수 Gate는 `Goal2_Gates.md`를 SSOT로 따른다.
