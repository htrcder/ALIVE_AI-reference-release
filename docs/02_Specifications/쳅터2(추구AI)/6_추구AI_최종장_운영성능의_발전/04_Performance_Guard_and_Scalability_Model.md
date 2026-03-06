# 04. 성능 가드 및 확장 모델

## 목적
- 대용량 로그에서도 초스피드 유지
- 탐색 폭발 방지

## 가드 원칙
- 전역 탐색 금지
- graph-local 탐색 우선
- depth/budget 상한 고정

## 샤딩 모델
- 논리 좌표 기반 분리
- Split Trigger 규격화
- index 재생성 결정론 유지

## 성능 목표(초안)
- 질의 응답: O(log n) 목표
- Farmer 작업: 작은 batch 단위
- RAM cap 명시적 설정