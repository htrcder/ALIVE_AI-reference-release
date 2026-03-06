# Goal2 MathLock Gate (Minimal 3 Tests) — LOCKED

이 문서는 **MathLock V2**(Goal2_MathLock_Spec_V2.md)의 *수학 상수/임계값/타이브레이커*가
코드 구현에서 **절대로 흔들리지 않도록** “최소 비용(3개 테스트)”으로 잠그기 위한 Gate 규격이다.

## 배치 위치 (문서)
- 이 파일은 **전역 영향**이므로 다음 폴더에 둔다.
  - `목표2달성을위한_헌법급중요문서/`

## 배치 위치 (코드/테스트)
- 테스트 파일은 **ALIVE_AI repo 루트 기준** 다음 위치에 둔다.
  - `tests/goal2/`
- 이 Gate는 **기존 테스트/기존 gate를 수정하지 않고**, “추가 테스트만”으로 구성한다.

## 구현자가 따라야 하는 최소 인터페이스 (코드)
Goal2 구현자는 다음 모듈을 추가해야 한다(파일명/심볼 고정):

- 파일: `src/goal2/mathlock.py`
- 제공해야 하는 함수(심볼명 고정):
  1) `get_mathlock() -> dict`
     - 리턴 dict 필수 키:
       - `"policy_version": str`  (예: `"mathlock_v2"`)
       - `"constants": dict[str, object]`
       - `"tiebreak_order": list[str]`
       - `"spec_path": str` (실제로 읽은 md 경로)
  2) `find_mathlock_spec_path() -> str`
     - `Goal2_MathLock_Spec_V2.md`를 찾는 결정론적 탐색 함수.
     - 허용 탐색 순서(하드락):
       1) 환경변수 `GOAL2_MATHLOCK_SPEC` (존재 시 최우선)
       2) repo 루트 아래 다음 후보를 순서대로:
          - `목표2달성을위한_헌법급중요문서/Goal2_MathLock_Spec_V2.md`
          - `spec/Goal2_MathLock_Spec_V2.md`
          - `docs/Goal2_MathLock_Spec_V2.md`
       3) 위 후보 전부 없으면 **ABORT(예외 발생)**

### 상수 하드코딩 금지
- MathLock 상수/임계값/타이브레이커는 **코드에 하드코딩 금지**.
- 반드시 `Goal2_MathLock_Spec_V2.md`에서 로드해야 한다.

## Gate (pytest) — 최소 3개
아래 3개 테스트는 “보험”이다. **딱 이 3개만으로도** CV 비용이 급감한다.

1) `test_mathlock_version_exact`
- `get_mathlock()["policy_version"] == "mathlock_v2"` 이어야 한다.

2) `test_mathlock_core_constants_frozen`
- 핵심 상수(최소 집합)만 고정 비교한다.
- 비교 대상(반드시 존재해야 함):
  - `POLICY_VERSION`
  - `DELTA_VERDICT`
  - `MIN_INDEPENDENT_SOURCES`
  - `RECENCY_HALF_LIFE_DAYS`
  - `EVIDENCE_GAIN_EPS`
  - `CONFIDENCE_TARGET`
  - `CACHE_TTL_HOURS`
- 값은 md에서 파싱한 값과 **완전 동일**해야 한다.

3) `test_mathlock_tiebreak_order_frozen`
- `tiebreak_order`가 md에 정의된 순서와 **완전 동일**해야 한다.
- Tie-breaker는 시스템의 모든 “동점 선택”에 강제 적용한다.

## 결정론 주의
- md 파싱은 정규식 기반으로 하되, 파싱 실패 시 “대충 통과” 금지. 반드시 FAIL.
- float 비교는 문서에 6자리 고정이 있으므로 문자열→Decimal로 읽어 정확히 비교(또는 float 허용 시 `repr` 비교 금지).

---
