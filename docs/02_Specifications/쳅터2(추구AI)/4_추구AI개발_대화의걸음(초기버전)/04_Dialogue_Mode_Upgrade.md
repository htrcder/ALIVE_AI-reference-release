# 04. GPT급 Dialogue Mode (그러나 Read‑Only)

대화 모드는 다음을 만족:

1. Context Window N=10 (UI 계층 관리)
2. SSOT Write 차단
3. 질문 재구성은 가능하지만 verdict 변경 불가

## LLM의 역할

- 질문을 자연어로 재정리
- 근거를 설명식으로 풀어쓰기
- 왜 UNKNOWN인지 친절히 설명

## LLM이 못하는 것

- 새 지식 저장
- claim 수정
- score 조정
- threshold 변경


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
