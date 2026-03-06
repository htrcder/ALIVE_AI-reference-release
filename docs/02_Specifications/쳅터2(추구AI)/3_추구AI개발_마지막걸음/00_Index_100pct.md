# Goal2 100% Completion Addendum Pack (V4)

이 문서 세트는 **Goal2(추구AI)**를 “실사용 가능(운영+품질 고정) 100%”에 가깝게 끌어올리기 위해,
현재 프로젝트의 **권위 문서/불변식/SSOT**를 절대 침범하지 않는 범위에서 **추가로 필요한 구현 규격 + Gate(검증)**를 고정한다.

## 0) 권위 / 우선순위
- 최상위: 헌법(제1~3) + 정리된 개론
- 그 다음: Goal1(Phase1~8 + Goal1End 코드) 불변식/SSOT 정의
- 그 다음: Goal2 기존 패치 문서(Goal2_*), Goal2 Product Package V4
- 본 Addendum는 **기존 Goal2/Goal1 문서와 충돌할 경우 즉시 무효(ABORT)**이며, 충돌이 발견되면 상위 문서로 되돌린다.

## 1) Non‑Modification Clause (Goal1 보호 조항)
아래 항목은 **절대 수정/재정의/우회 금지**:
- Payload SSOT = `artifacts/goal1/zshard_goal1.zbin`
- History SSOT = `artifacts/goal1/slots_goal1.log` (replay의 유일한 진실)
- Turns log = `artifacts/goal1/turns_goal1.log` (SSOT 아님)
- Append‑only 원칙, logical coordinate(x,y) 불변, strict-json, safe‑write protocol(Write→fsync→Rename→Dir_fsync)
- 기존 테스트(`pytest -q`, `python -m tools.phase8_gate` 등) 결과/의미 변화 금지 (Silent behavior change 금지)

## 2) Addendum 구성
- 01) Evalset + Auto Scorer Spec
- 02) Web/PDF Ingest 현실 대응 Spec
- 03) Epistemic Promotion (RUMOR→VERIFIED) Policy Spec
- 04) Self‑Question + Recheck Strategy Spec
- 05) Runtime Observability + Speed Layer Spec
- 06) Answer Policy Standard Spec
- 07) 100% Extension Gates (Add‑On Gate pack)

## 3) “100%”의 정의(고정)
다음 6개 영역이 **Gate로 수치화되어 지속적으로 PASS**할 때 “100%”로 간주한다:
1) 정량 평가셋/채점기(회귀 방지)
2) 수집(웹/문서) 실패·변형·노이즈 대응
3) 신뢰도/루머→확정 승격의 결정론적 정책
4) 자가 질문/재탐색 루프의 실효성(예산/중단/수렴)
5) 운영(속도/장애/관측/재현성)
6) 답변 정책(사실/추론/가정 분리 + 출처 규칙)

