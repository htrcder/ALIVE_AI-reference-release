# 01. Runtime / Farmer / Searcher / Cloud Architecture (v2)

## 목적
- 로컬 AI + 클라우드 Farmer 분산 인지 구조 설계
- 개인 AI + 전역 지식 통합 모델

## 구조 개요
### Local AI (Searcher 중심)
- 사용자 질의 즉시 처리
- 개인 로그/정책/민감 정보 로컬 저장
- 빠른 index 기반 응답

### Cloud Farmer
- 전역 지식 축적
- 패턴 압축 및 메타-Claim 생성
- 수렴 루프 장기 실행
- 대규모 재정렬 및 통합

## 동기화 전략
- Cloud → Local: 메타 지식 pull
- Local → Cloud: 선택적 push (비민감 데이터)
- 충돌 시 Local 우선 정책 가능

## 설계 원칙
- 논리 좌표 불변 유지
- SSOT 충돌 시 재구성
- 네트워크 단절 시 로컬 독립 동작 가능