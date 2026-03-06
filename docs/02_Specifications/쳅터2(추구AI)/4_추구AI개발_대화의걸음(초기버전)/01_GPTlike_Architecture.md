# 01. GPT급 느낌을 만드는 구조 (그러나 헌법 불변, v4.1)

## 1) Dual Channel Model

### Channel A (Truth Channel) — 결정론 영역
- ReasonerOutput (verdict/route/unknown-reason 등)
- cited_claim_ids
- score / threshold 결과
- SSOT 기반 verdict (LLM과 무관)

### Channel B (Expression Channel) — LLM 영역
- Tone
- 문장 연결
- 요약 방식
- 비유 / 설명 방식

중요:
- Channel B는 Channel A를 수정할 수 없다.
- Channel A는 LLM 출력과 무관하게 이미 결정되어 있어야 한다.

---

## 2) Citation Envelope (v4 핵심)

LLM 입력은 단순 ExportV5가 아니라 아래 구조로 전달:

```json
{
  "verdict": "OK | UNKNOWN",
  "detail": "...",
  "citations": [
    {
      "claim_id": "...",
      "summary": "...",
      "confidence": 0.82
    }
  ],
  "policy": {
    "threshold": 0.7,
    "budget_used": 3
  }
}
```

LLM 제약(v4.1):
- “citations 밖 개념/단어 금지” 같은 의미 기반 검증은 사용하지 않는다(비결정성).
- 대신 **인용 태그 `[[CIT:<claim_id>]]` 강제 + 사실 단정 패턴 제한**으로 경계를 결정론적으로 잠근다.
- citation hash는 LLM이 아니라 Renderer가 후처리로 부착한다. (`<!--alive:cithash=...-->`)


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
