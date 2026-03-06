# 15) Deterministic IDF Poisoning Defense Spec (V4 Addendum)

목표: 악의적인 봇이나 스팸 도메인이 특정 키워드를 무한 생성하여 시스템의 역문서 빈도(IDF) 통계를 마비시키는 결정론적 백도어 공격을 **계급 가중치 통계(Tier-Weighted IDF)**로 원천 차단한다.

## 0. 권위 및 불변식 연동
- 본 명세서는 `09_Claimization_Bottleneck_Resolution`의 1.1항 통계 공식을 패치한다.
- 데이터의 가치는 단순 출현 횟수가 아닌, `03_Epistemic_Promotion_Policy_Spec`에 정의된 `Source Reliability Map`의 출처 계급(Tier)에 의해 수학적으로 지배받아야 한다.

## 1. 계급 가중치 적용 역문서 빈도 (TW-IDF)
단어의 출현 빈도($DF$)를 계산할 때 문서의 개수를 단순히 +1 하는 것을 금지한다.

### 1.1 수학적 공식 변경
- 기존 공식: $DF(token) = \sum (1)$
- **변경 공식:** $Weighted\_DF(token) = \sum (1 \times Tier\_Weight)$
- **계급 가중치(Tier_Weight) 바인딩 상수 예시:**
  - Tier A (공식 기관/논문): `1.0`
  - Tier B (주요 언론): `0.5`
  - Tier C (일반 블로그): `0.05`
  - Tier D (커뮤니티/익명): `0.001`

### 1.2 공격 무력화 연산 결과
- 특정 공격자가 Tier D 도메인에서 "Apple"이라는 단어를 100만 번 반복 작성하더라도, $Weighted\_DF$ 산출 시 $1,000,000 \times 0.001 = 1,000$ 수준으로 수학적 압축(Penalty)이 가해진다.
- 반면 Tier A 도메인에서 1,000번 언급된 단어는 $1,000 \times 1.0 = 1,000$의 가치를 온전히 인정받는다.
- 이를 통해 악의적인 노이즈 주입이 글로벌 $T_{idf}$ 커트라인을 왜곡하는 것을 물리적으로 차단한다.

## 2. 검증 Gate (G_DEFENSE_IDF_POISONING)
- **입력:** Tier A 픽스처 데이터 100건과 의도적으로 특정 단어를 10만 번 반복 삽입한 Tier D 픽스처 데이터.
- **PASS 조건:** Tier D의 노이즈 폭격에도 불구하고 캘리브레이션 에포크에서 산출된 해당 단어의 $Weighted\_DF$ 값이 조작 전과 수학적으로 오차 범위 내에 수렴하여, $T_{idf}$ 임계치가 정상 유지됨을 증명해야 한다.