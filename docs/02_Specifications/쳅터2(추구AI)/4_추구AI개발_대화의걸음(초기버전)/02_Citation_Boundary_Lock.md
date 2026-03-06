# 02. Citation Boundary Lock (v4.1 — Deterministic)

목표:
- LLM이 SSOT/ReasonerOutput 밖 사실을 “단정”하지 못하도록 차단
- 규칙은 **의미/개념 해석 금지**(비결정성) → **문자열/태그 기반 결정론 규칙**으로만 구성

---

## 1) 핵심 규칙 (태그 강제 + 사실 단정 패턴 제한)

### R1. 최소 1개 인용 태그 필수
LLM 출력에는 아래 태그가 **최소 1개** 포함되어야 한다.

- `[[CIT:<claim_id>]]`

조건:
- `<claim_id>`는 LLM 입력의 `citations[].claim_id` 중 하나여야 한다.
- 위 조건을 만족하지 못하면: **UNKNOWN**으로 downgrade (reason=`NO_CIT_TAG`)

### R2. “사실 단정” 문장에는 인용 태그가 같은 줄에 있어야 한다
아래 문자열(부분일치) 중 하나라도 포함된 **라인(line)** 은 “사실 단정 라인”으로 간주한다.

- 한국어: `이다`, `입니다`, `확실`, `사실`, `결론`, `반드시`, `항상`, `절대`, `증명`, `확정`
- 영어: `is`, `are`, `therefore`, `must`, `always`, `never`, `proven`, `confirmed`, `fact`

규칙:
- “사실 단정 라인”에는 반드시 `[[CIT:` 태그가 포함되어야 한다.
- 없으면: **UNKNOWN**으로 downgrade (reason=`ASSERT_WITHOUT_CIT`)

주의:
- 이 규칙은 자연어 의미 해석을 하지 않는다.
- 단순 문자열 매칭이므로 결정론적이다.

### R3. LLM은 “표현/요약/연결”만 한다
LLM은 다음을 할 수 있다:
- citations.summary를 문장으로 풀어쓰기
- 문장 연결, 톤 조절, 비유(단, 사실 단정 패턴이 들어가면 R2 적용)
- 질문자의 이해를 돕는 구조화(목차/불릿/요약)

LLM은 다음을 하면 안 된다(차단 대상):
- citations에 없는 **새 사실**을 단정
- threshold/정책을 재해석하여 verdict를 바꾸려 시도
- SSOT write를 유도하는 payload 포함(G11에 의해 write 자체는 Abort)

---

## 2) Deterministic Citation Hash (LLM 비의존, Renderer 후처리)

### 목표
- “어떤 근거로 말했는지”를 렌더러가 **결정론적으로 봉인**한다.
- 해시 생성/부착은 LLM이 아닌 **Renderer** 책임이다. (LLM 출력 변동성 제거)

### Canonical Input
Renderer는 아래 구조를 **canonical JSON**으로 만든다.

```json
{
  "verdict": "OK|UNKNOWN",
  "used_claim_ids": ["c01","c02"],
  "confidence_milli": {"c01": 820, "c02": 700}
}
```

규칙:
- `used_claim_ids`는 오름차순 정렬
- `confidence_milli`는 `round(confidence * 1000)`의 정수
- JSON 직렬화는:
  - 키 정렬(sort_keys=True)
  - 공백 없음(separators=(',',':'))
  - UTF-8 인코딩

### Hash
- `cithash = sha256(canonical_json_bytes).hexdigest()`

### Attachment Format (Renderer가 추가)
Renderer는 출력의 마지막 줄에 아래를 추가한다.

- `<!--alive:cithash=<hex>-->`

LLM 출력 텍스트에 “숨겨 넣기” 금지. (LLM 비결정성 제거)

### Validation
Post-Validator는:
- 출력에서 `alive:cithash`를 추출
- 동일 규칙으로 재계산한 해시와 비교
- 불일치 시: **ABORT** (error=`CIT_HASH_MISMATCH`) 또는 정책에 따라 **UNKNOWN** downgrade

권장:
- CI/Gate에서는 ABORT로 Fail-fast
- 사용자 런타임에서는 UNKNOWN downgrade 허용 가능(선택)

---

## 3) 금지 행위 요약

- citations 밖 상식/외부 세계 추정/새 사실 단정
- verdict/threshold 재해석(LLM은 판단 주체가 아님)
- 해시를 LLM이 생성/삽입/수정하려는 시도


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
