# ALIVE_AI — LLM v4.1 (GPT‑like Conversation, Constitution Safe)

목표:
- ChatGPT급 "느낌"의 자연어 대화
- 그러나 Kernel / SSOT / Deterministic Replay 절대 불변
- LLM은 사고 주체가 아니라 “표현 + 제한된 추론 보조계층”

v4.1 핵심 업그레이드(결정론 강화):
1. Citation Boundary Lock을 **의미 기반 → 태그/문자열 기반**으로 변경(결정론)
2. Deterministic Citation Hash를 **LLM 비의존**으로 변경(Renderer 후처리)
3. Replay에서는 LLM 0-call을 Gate로 잠금
4. Tone variance는 “verdict 동일성”만 Gate로 검증(텍스트 동일성 금지)

이 문서는 기존 ALIVE_AI.zip 구조(agent.py / llm_client.py)를 깨지 않고
상위 계층으로 확장하는 설계 문서이다.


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
