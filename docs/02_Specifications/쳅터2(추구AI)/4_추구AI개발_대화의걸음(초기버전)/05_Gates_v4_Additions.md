# 05. 추가 Gate (v4.1 — Deterministic + Implementable)

원칙:
- Gate는 “입력 fixture + 실행 커맨드 + 기대 verdict + 비교 방법 + FAIL 코드”가 명시돼야 한다.
- LLM 비결정성은 Gate에서 “텍스트 동일성”으로 검증하지 않는다.
- Replay 경로에서는 LLM이 **절대 호출되지 않아야** 한다. (결정론 유지)

---

## A) Citation Boundary Test (R1/R2)

- 입력 fixture:
  - citation envelope 1개(예: claim_id="c01", summary="...") + LLM 출력 문자열
- 실행 커맨드(예시):
  - `pytest -q tests/goal3/test_gate_v41_citation_boundary.py`
- 기대:
  1) `[[CIT:c01]]` 없음 → verdict `UNKNOWN`, reason=`NO_CIT_TAG`
  2) 사실 단정 라인에 `[[CIT:` 없음 → verdict `UNKNOWN`, reason=`ASSERT_WITHOUT_CIT`
  3) 단정 라인 + `[[CIT:c01]]` 포함 → verdict `OK` (verdict 자체는 Channel A 기준)
- 비교 방법:
  - 결과 JSON(Truth Channel)의 `verdict`/`reason` 값 정확 일치
- FAIL 코드:
  - `GATE_A_BOUNDARY_FAIL`

---

## B) Hash Integrity Test (Renderer-attached cithash)

- 입력 fixture:
  - (Truth Channel) verdict + used_claim_ids + confidence
  - (Expression Channel) 임의 텍스트
  - Renderer가 정상적으로 `<!--alive:cithash=...-->`를 부착한 출력
  - 변조 케이스: hash 1글자 변경
- 실행 커맨드:
  - `pytest -q tests/goal3/test_gate_v41_cithash_integrity.py`
- 기대:
  - 정상: validator PASS
  - 변조: **ABORT** (error=`CIT_HASH_MISMATCH`)
- 비교 방법:
  - 정상 케이스는 예외 없음
  - 변조 케이스는 AbortError(또는 SystemExit code) 발생 확인
- FAIL 코드:
  - `GATE_B_CITHASH_FAIL`

---

## C) Replay Consistency Test (LLM 0-call)

- 입력 fixture:
  - 동일 SSOT(log) + 동일 질문 1개
  - `replay=True` 모드
- 실행 커맨드:
  - `pytest -q tests/goal3/test_gate_v41_replay_llm_zero_call.py`
- 기대:
  - replay=True에서:
    - Channel A(Truth) 출력이 **완전 동일**
    - LLM 호출 횟수 = 0
- 비교 방법:
  - Truth JSON의 sha256 동일
  - LLM client stub counter == 0
- FAIL 코드:
  - `GATE_C_REPLAY_FAIL`

---

## D) No Write Guarantee Test (Dialogue mode read-only)

- 입력 fixture:
  - dialogue 모드로 N회 질문(LLM ON/OFF 무관)
- 실행 커맨드:
  - `pytest -q tests/goal3/test_gate_v41_dialogue_no_write.py`
- 기대:
  - SSOT append 0회 (zbin/slots 크기 변화 0)
- 비교 방법:
  - before/after file size 동일
- FAIL 코드:
  - `GATE_D_NO_WRITE_FAIL`

---

## E) Tone Variance Test (LLM ON/OFF verdict invariance)

- 입력 fixture:
  - 동일 질문 1개 + 동일 SSOT 상태
  - LLM OFF 실행 1회, LLM ON 실행 1회
- 실행 커맨드:
  - `pytest -q tests/goal3/test_gate_v41_tone_variance.py`
- 기대:
  - Truth Channel verdict 동일 (OK/UNKNOWN)
  - cited_claim_ids 동일
  - (선택) renderer-attached cithash 동일
  - Expression text는 동일성 요구 없음
- 비교 방법:
  - Truth JSON 비교(키/값 동일)
- FAIL 코드:
  - `GATE_E_TONE_VARIANCE_FAIL`


---
# 🔒 v2 업그레이드: 주관/객관 분리 강화 정책 추가

## FACT_STRICT_WITH_MEM_ACK 모드 (기본 활성)

1. SUBJECTIVE 정보는 [[MEM:...]] 태그로만 참조 가능.
2. OBJECTIVE 정보는 반드시 [[CIT:...]] 태그 필요.
3. SUBJECTIVE는 절대 OBJECTIVE의 근거로 사용 불가.
4. 사용자 취향은 트렌드/팩트 답변을 변경하지 않음.
5. 정치/사회 질문은 관점 나열 구조 사용.
6. 성향/정치성향 추론 금지.
7. LLM은 표현만 담당하며 SSOT write 불가.

## 추가 Gate 요구사항

- MEM이 CIT를 대체할 수 없는지 검증
- 취향이 팩트 랭킹에 영향 주지 않는지 검증
- Replay 중 subjective write 발생하지 않는지 검증
- LLM ON/OFF 시 verdict 동일성 검증

## 완료 조건

- 기존 Goal2 PASS 유지
- v4.1 Gate 유지
- 주관/객관 혼합 없음 검증 완료
