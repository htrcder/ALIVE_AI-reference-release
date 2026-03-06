# 08) Execution Checklist (V4 Addendum)

이 체크리스트는 “사용자가 지금 무엇을 해야 하는지” 기준으로,
100% 달성을 위한 구현/검증 순서를 고정한다. (구조 변경 제안 아님)

## Step 1 — Gate scaffold
1. `G_EVAL_00_FORMAT`부터 실행 가능한 형태로 Gate 프레임을 만든다.
2. Gate는 기존 Gate를 수정하지 않고 **추가**한다.
3. Gate runner는 최소 1개 명령으로 전체 실행 가능해야 한다.

## Step 2 — Evalset 구축
1. questions.jsonl 200개를 만든다(자주 쓰는 질문  + edge case).
2. labels.jsonl에 “치명 위반” 규칙을 전부 켠다.
3. scorer를 만들고 3회 반복 동일 결과를 확인한다.

## Step 3 — Ingest replay
1. 대표 source_set 20개를 선정한다(HTML/PDF/표 포함).
2. recorded bytes 저장을 구현한다.
3. replay 시 canonical_text/ClaimBatch가 동일한지 Gate로 고정한다.

## Step 4 — Epistemic promotion
1. ClaimKey golden vectors를 만든다.
2. score/threshold/time/conflict Gate를 통과시킨다.
3. DISPUTED 해소 실패 시 UNKNOWN으로 내려가는지 확인한다.

## Step 5 — Self-question + recheck
1. gap detection이 실제로 gap을 잡는지 확인한다.
2. 예산 초과/무한루프 방지 Gate를 통과시킨다.

## Step 6 — Runtime + Answer policy
1. trace schema부터 고정한다.
2. 캐시 키 결정론 Gate 통과
3. 답변 섹션/인용 연결 Gate 통과

## Step 7 — 최종: 회귀 방지
1. 기준 리포트(baseline)를 고정한다.
2. 평균 -3p 이상 하락 시 FAIL 되도록 regression gate를 켠다.

