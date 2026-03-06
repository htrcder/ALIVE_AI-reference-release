# 03. Risk Isolation Layer (v4.1)

GPT급 대화에서 가장 큰 리스크:

1) Hallucination (근거 밖 사실 단정)
2) Tone drift (표현이 사실처럼 오해 유발)
3) Policy override (LLM이 verdict/threshold를 바꾸려 시도)
4) Non-deterministic divergence (LLM 변동이 결정론 영역을 오염)

v4.1은 이를 아래 방식으로 차단한다.

---

## A) Expression Sandbox (LLM 출력 격리)

LLM 출력은 “Expression Channel 문자열”로만 취급한다.
Renderer/Post-Validator에서 결정론적 검사만 수행한다.

- R1: `[[CIT:<claim_id>]]` 최소 1개 강제 (citations에 존재하는 claim_id만 허용)
- R2: “사실 단정 라인”에는 `[[CIT:` 태그 동반 강제 (문자열 매칭, 의미 해석 금지)
- R3: forbidden pattern/길이 제한(선택) — 문자열 기반 규칙만 허용

주의:
- “citations 밖 개념 금지” 같은 의미 기반 검증은 사용하지 않는다(비결정성).

---

## B) Replay Hard Lock (LLM 0-call)

replay=True:
- LLM 완전 차단(호출 0회)
- Truth Channel 출력 완전 동일
- Renderer는 deterministic 템플릿만 사용 가능(선택)

이 규칙은 Gate C로 잠긴다.

---

## C) Policy Freeze

threshold/budget는 LLM 입력에 “참고용”으로만 전달된다.
- LLM은 verdict를 바꿀 수 없고,
- Renderer는 verdict를 Channel A에서만 표시한다.

---

## D) Deterministic Citation Hash (LLM 비의존)

- 해시는 Renderer가 canonical JSON에서 계산하고,
- 출력 마지막에 `<!--alive:cithash=...-->`로 부착한다.
- LLM 텍스트는 해시에 관여하지 않는다.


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
