# 06) Answer Policy Standard Spec (V4 Addendum)

목표: 사용자가 신뢰할 수 있는 답변 형식을 “정책”으로 고정한다.
(사실/추론/가정 분리, 출처 규칙, UNKNOWN 규칙)

## 0) Output shape (Product IO Contract 연동)
Goal2 Product IO Contract V4의 Query Output을 따른다.
본 문서는 answer_text 구성 규칙을 추가한다.

## 1) 필수 분리 규칙
answer_text는 아래 섹션을 순서대로 포함한다(존재하는 섹션만):
1) 결론(Conclusion)
2) 근거(Facts) — 반드시 cited_claim_ids에 대응
3) 추론(Inference) — Facts로부터의 논리적 연결(명시)
4) 불확실/가정(Assumptions/Unknowns) — UNKNOWN 조건 명시
5) 다음 행동(Next checks) — self-question이 생성된 경우 요약

## 2) 금지 규칙
- cited_claim_ids 없이 사실을 단정 금지(라벨에서 예외가 없는 한)
- DISPUTED/PROVISIONAL만 존재할 때 VERIFIED처럼 서술 금지
- as_of 이후 정보로 결론 확정 금지

## 3) UNKNOWN 규칙(결정론)
UNKNOWN을 반환해야 하는 최소 조건:
- start/target 좌표 부재(Goal1 규칙)
- 근거 부족(min_citations 미달)
- active_conflict(DISPUTED)이며 해소 불가
- 수집 실패로 근거 확보 불가

## 4) Gates
- G_ANS_00_SECTION: 섹션 구조 검증
- G_ANS_10_CITE_LINK: cited_claim_ids가 Facts에 실제로 연결됨
- G_ANS_20_NO_ASSERT: 무근거 단정 탐지(규칙 기반)
- G_ANS_30_UNKNOWN: UNKNOWN 조건 충족 시 UNKNOWN 반환
