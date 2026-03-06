# Goal2_Impl_Details_L2_Space — 좌표/의미공간/태깅 (Goal1 정합)

L2는 “의미 → 좌표”의 결정론 변환을 다룬다.
단, Goal2는 **Goal1의 좌표 체계(x,y int)** 및 “좌표 불변” 규칙을 침범할 수 없다.

---

## 1) 좌표 타입 (SSOT by Goal1)
- Node 좌표는 `(x:int, y:int)`로 표현한다. (Goal1 `NodeMeta.x/y`)
- Goal2는 좌표를 재인코딩/비트패킹/압축 규격을 새로 정의하지 않는다.
- 좌표 생성/할당 로직이 필요하면 Goal1의 ingest/translator 경로를 호출한다.

---

## 2) semantic_signature → coord (결정론)

### 2.1 semantic_signature (정의)
- 입력 텍스트에서 금지 키/원문 blob을 제거한 뒤,
- 정규화(normalization_id 고정)된 토큰 시퀀스를 만든다.
- signature는 반드시 **deterministic JSON**으로 직렬화 가능해야 한다.

### 2.2 coord 생성 규칙
- 동일 `semantic_signature` + 동일 `split_rules.log` + 동일 `shard_id` →
  동일 `(x,y)` 산출
- 산출 방법은 Goal1의 “deterministic hash → 좌표 후보 → 충돌 처리” 규칙을 따른다.
- Goal2는 충돌 정책을 변경하지 않는다. (변경 필요 시 ABORT + 권위 문서 요청)

---

## 3) 스코프 규칙
- `LOCAL`: 동일 shard 내 2-hop 이내
- `LINKED`: split_rules 기반 연결된 shard(Goal1 router 규칙)
- `GLOBAL`: 전체 shard(단, Gate/fixture 기반으로만 결정론 증명)

---

## 4) 금지사항
- 좌표를 “임의 재배치/디프래그로 논리좌표 변경” 금지
- 태그/테마를 좌표 자체에 인코딩하여 좌표 의미를 바꾸는 행위 금지
- LLM이 좌표를 생성/수정하는 행위 금지

---

## 5) Abort 조건
- 동일 입력인데 (x,y) 산출이 달라짐 → Abort (결정론 위반)
- 좌표 변경 시도 감지 → Abort (불변식 위반)
