# Goal2_Impl_Details_Core (L3 + L6 중심) — 해석 0

본 문서는 Goal2 구현자가 “어떤 구조를 어떤 함수/파일 경계로” 만들지 **애매함 없이** 고정한다.
Goal1 코드와의 정합성(경로/SSOT/Strict JSON)은 **Goal1 구현을 SSOT**로 따른다.

---

## 1) 파일/모듈 경계 (Goal1 변경 금지)

Goal2는 아래 신규 모듈을 **추가**할 수 있으나, Goal1의 동작/테스트를 변경하지 않는다.

- `src/goal2/` (신규)
  - `ingest/` : L1~L2 (fetch/parse/extract)
  - `commit/` : L3 (SSOT write validator wrapper; 실제 write는 Goal1 kernel 호출)
  - `engine/` : L4 (교점 탐색/전략 스위치; Reasoner는 Goal1 우선 호출)
  - `scheduler/` : L6 (budget/suspend/resume; Goal1 invariant 준수)
  - `gates/` : Gate test utilities (pytest)

Goal1 SSOT 경로는 **Goal1Paths**를 사용한다:
- payload SSOT: `zshard_goal1.zbin`
- history SSOT: `slots_goal1.log`
- turns log: `turns_goal1.log`

---

## 2) Claim 객체 (SSOT 저장 단위) — Minimal Locked Schema

SSOT에 저장되는 payload(Claim)는 **원문 덩어리 없이** “짧은 주장 + 출처 + 해시”만 가진다.

※ 예외(허용): 결정론 replay를 위한 **시스템 생성 응답/설명 텍스트**는 zbin payload로 저장 가능하다.
   - 단, 외부 원문 전문(HTML/PDF/기사 전체)을 포함하지 않는다(요약/claim 기반만).

### 2.1 ClaimPayload (JSON-like dict, zbin에 직렬화)
필드(필수):
- `id`: str (deterministic; e.g. sha256 of (source_hash + segment_hash + normalized_text))
- `text`: str (짧은 문장; MAX_CLAIM_BYTES 내)
- `provenance`: object
  - `source_id`: str
  - `source_type`: "url" | "rss" | "pdf" | "api" | "text"
  - `raw_bytes_hash`: str (sha256 hex)
  - `segment_hash`: str (sha256 hex)
  - `parser`: str (id@version)
- `time`: object
  - `observed_bucket`: int (e.g. day-bucket unix)
  - `event_time`: int | null
- `label`: "fact" | "rumor" | "uncertain"

금지(절대 포함 금지):
- `raw_html`, `full_text_body`, `external_document_blob`
- banned-key set: question/raw/snippet/html/text/body/content/evidence/transcript/prompt

### 2.2 Size Caps (Hard Gate)
- `MAX_CLAIM_BYTES`: 4096 bytes (UTF-8 기준)
- provenance 내부 문자열 총합: 1024 bytes 초과 금지

초과 시 처리:
- Reject(스킵) 가능. 단, **SSOT write 시도 자체는 금지**.

---

## 3) SSOT Write Validator (Hard Gate) — 인터페이스 고정

Goal2는 SSOT write 직전에 반드시 다음 함수를 호출한다.

### 3.1 Interface
- `validate_goal2_write(claim_payload: dict) -> None`
  - PASS: return None
  - FAIL: raise AbortError

### 3.2 검사 항목 (모두 필수)
1) 금지 필드 존재 여부: raw_html/full_text_body/external_document_blob
2) banned-key walk 검사 (Goal1 ExportV5 validator와 동일 방식)
3) 크기 제한: MAX_CLAIM_BYTES
4) 결정론 해시:
   - 동일 (raw_bytes_hash, segment_hash, parser, normalization_id) → 동일 claim id/text 산출
   - 불일치 발견 시 Abort

---

## 4) Suspend/Resume Snapshot — Minimal Structure

Goal2 Scheduler는 “정확히 이 정보만” 스냅샷으로 들고 간다(SSOT 아님).

- `snapshot_id`: str
- `pending_queue`: list (event ids only)
- `budget_state`: object (counters only)
- `resume_marker`: object
  - `slots_offset`: int
  - `zbin_offset`: int

금지:
- raw external bytes, full docs, html

---

## 5) LLM Isolation (No-Write Enforcement)

LLM(또는 자연어 생성기)은:
- SSOT payload를 생성/수정/append 할 권한이 없다.
- LLM 입력은 “pre-structured JSON”만 허용(Goal2_Execution_Semantics_Lock.md의 schema).
- LLM 출력은 SSOT write 후보로 사용 금지. (오직 사용자 출력에만 사용)

위반 시 Abort.
