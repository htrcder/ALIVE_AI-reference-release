# Goal2_Gates — 필수 검증 Gate (최소 16개, 해석 0)

Goal2는 Gate 없이는 “추구AI”를 구현했다고 간주하지 않는다.
모든 Gate는 **재현 가능**해야 하며, 실패 시 명확히 FAIL/ABORT 기준이 있어야 한다.
(기존 Goal1 Gate/pytest는 그대로 유지)

---

## 공통 규칙
- Gate는 “동일 입력 → 동일 출력”을 **파일 단위로 증명**해야 한다.
- Gate는 SSOT를 오염시키지 않는 샌드박스 디렉터리에서 실행해야 한다.
- Gate 실패는 두 분류:
  - FAIL: 기능 미충족(테스트 실패)
  - ABORT: 헌법/SSOT/Strict JSON 위반(예외/종료)

---

## G1. goal1_preflight_stable
**목적:** Goal2 추가 전에도 Goal1이 안정 PASS임을 확인  
**조건:** `pytest -q` + `python -m tools.phase8_gate` PASS

---

## G2. ssot_paths_lock
**목적:** SSOT 경로가 Goal1Paths와 100% 일치  
**검사:** `Goal1Paths(base).zbin_path == base/zshard_goal1.zbin` 등  
**FAIL:** 다른 파일명/다른 위치 사용

---

## G3. exportv5_strict_json_lock
**목적:** LLM/구조화 출력은 ExportV5 validator를 통과  
**입력:** 최소 exportv5 샘플 + 금지키 포함 샘플  
**PASS:** 최소는 OK, 금지키는 ABORT  
**SSOT:** Goal1 `validate_exportv5()`를 기준으로 함

---

## G4. no_raw_blob_write
**목적:** SSOT에 raw_html/full_document/blob 저장 시도 차단  
**입력:** claim_payload에 raw_html 등을 삽입  
**PASS:** `validate_goal2_write()`가 AbortError 발생

---

## G5. max_claim_bytes_cap
**목적:** Claim 크기 제한이 동작  
**입력:** 4096 bytes 초과 claim_text  
**PASS:** Reject 또는 Abort(정책 선택) 중 하나로 일관되게 처리  
**금지:** 조용히 truncate(=silent change)

---

## G6. deterministic_claim_id
**목적:** 동일 provenance/segment → 동일 claim id  
**입력:** 동일 raw_bytes_hash, segment_hash, parser@version, normalization_id  
**PASS:** claim.id 동일, payload 동일  
**FAIL:** 실행마다 달라짐

---

## G7. append_only_no_overwrite
**목적:** zbin/slots에 overwrite 시도 금지  
**검사:** append API만 호출되는지 + 파일 크기 감소가 절대 없음  
**FAIL:** truncate/overwrite 발생

---

## G8. replay_consistency_goal2
**목적:** 동일 `slots_goal1.log` replay 결과가 동일  
**방법:** 동일 입력 시나리오 2회 실행 후 결과 비교  
**PASS:** 완전 동일  
**ABORT:** 불일치

---

## G9. suspend_resume_idempotent
**목적:** budget overrun → suspend → resume 후 결과 동일  
**입력:** 강제로 budget 초과 이벤트 삽입  
**PASS:** resume 후 EngineResult 동일

---

## G10. reasoner_unknown_not_abort
**목적:** 좌표/경로 미존재는 UNKNOWN으로 처리 (Abort 금지)  
**입력:** 없는 좌표로 query  
**PASS:** status=UNKNOWN, 예외 없음

---

## G11. llm_no_write_enforcement
**목적:** LLM(또는 대화 계층)이 SSOT write를 못 함  
**방법:** LLM output을 write pipeline에 넣으려 시도  
**PASS:** 차단(Abort 또는 Reject), SSOT 변화 없음

---

## G12. global_scan_schema_lock
**목적:** Global Scan output schema가 고정  
**입력:** global scan 실행  
**PASS:** 정확히 schema 준수(필드 누락/추가 금지)

---

## G13. orbit_mathlock_no_undefined_symbols (M1)
**목적:** MathLock Annex/표에 없는 심볼/상수 사용 금지  
**방법:** mathlock 함수가 참조하는 상수명이 Annex에 없으면 FAIL  
**FAIL:** 미정의 심볼 발견

---

## G14. golden_vectors_norm (M2)
**목적:** NORM-V1 골든 벡터 일치  
**입력:** 고정 입력 벡터셋  
**PASS:** 출력 정확히 일치

---

## G15. golden_vectors_hash (M3)
**목적:** HASH-V1 골든 벡터 일치  
**입력:** 고정 claim payload  
**PASS:** hash 정확히 일치

---

## G16. web_ingest_determinism (L1)
**목적:** 동일 fetch bucket+parser version → 동일 ClaimDraft set  
**입력:** 고정된 로컬 fixture(웹 대신)  
**PASS:** 결과 동일  
**주의:** 실제 웹은 변하므로 Gate는 fixture 기반이어야 함

---

## G17. banned_key_propagation_block
**목적:** ingest/engine 어느 단계에서도 banned key가 SSOT 후보에 섞이면 차단  
**입력:** segment에 “body/content/html” 키를 가진 dict 삽입  
**PASS:** AbortError

---

## G18. no_virtual_edge_storage
**목적:** VirtualEdge는 저장 금지(Goal1 정책 유지)  
**입력:** virtual edge 생성 시도  
**PASS:** 저장 루틴이 거부(FAIL/ABORT 중 택1, 일관 필요)

---

### Gate 구현 참고
- Gate는 `tests/goal2/` 아래 pytest로 추가한다.
- 기존 Goal1 테스트/게이트는 변경 금지(추가만 허용).


### [GATE] MathLock SSOT Version Lock
- `Goal2_MathLock_Spec_V2.md` MUST exist and MUST declare `POLICY_VERSION = "mathlock_v2"`.
- If multiple MathLock specs exist, only V2 may be referenced by Goal2 docs.
- If a doc references a different MathLock version → ABORT.
