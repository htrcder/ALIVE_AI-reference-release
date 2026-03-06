# ALIVE_AI Reference Release (한국어 안내)

**AI-generated documentation notice**  
This document and the current public reference-release folder structure were prepared through an AI-assisted workflow based on the author's direction. See `03_AI_ASSISTED_DISCLOSURE.md` for roles, scope, and limitations.

이 저장소는 **ALIVE_AI 프로젝트의 참조용 공개본(reference release)** 입니다.

이 저장소에는 다음이 함께 포함됩니다.
- 현재 구현 코드 (`src/`, `tests/`, `tools/`)
- 권위 문서 / 불변식 문서 (`docs/01_Constitution/, docs/02_Specifications/`)
- 참고/확장 설계 문서 (`docs/20_REFERENCE/`)

## 이 공개본의 목적
- 완성 제품 배포가 아니라 **구조/설계/구현 방향의 보존 및 공유**
- 포크 후 독립적으로 발전 가능한 기준점 제공

## 중요한 구분
- **현재 구현 코드**와 **미구현 설계 문서**가 함께 있습니다.
- 구현/부분 구현/미구현 구분은 `00_PROJECT_STATUS.md`를 먼저 확인하세요.
- 문서 우선순위/충돌 처리 기준은 `02_AUTHORITY_ORDER.md`를 확인하세요.

## AI 위임/작성 관련
이 프로젝트는 작성자의 개념 원안(예: `추구AI미.txt`)을 바탕으로,
설계/계획/프롬프트/코드/테스트/문서 작업의 상당 부분이 AI 보조/위임 워크플로를 통해 진행되었습니다.
상세 내용은 `03_AI_ASSISTED_DISCLOSURE.md`에 정리되어 있습니다.

## 빠른 확인 순서
1. `README.md` (영문 메인 안내)
2. `00_PROJECT_STATUS.md`
3. `02_AUTHORITY_ORDER.md`
4. `01_HOW_TO_RUN.md`
5. `docs/01_Constitution/ → docs/02_Specifications/ → docs/20_REFERENCE/`

## 주의
- 이 저장소는 참조 릴리즈이며, 작성자가 적극 유지보수/기능 개발을 계속하는 저장소가 아닐 수 있습니다.
- 외부 사용자는 포크 후 독립적으로 검증/개발/보완해야 합니다.
