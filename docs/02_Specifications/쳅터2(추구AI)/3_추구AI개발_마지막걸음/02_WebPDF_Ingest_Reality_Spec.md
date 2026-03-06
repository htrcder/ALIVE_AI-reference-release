# 02) Web/PDF Ingest 현실 대응 Spec (V4 Addendum)

목표: 웹/문서 수집이 “명세대로”가 아니라 “현실에서 깨지지 않게” 동작하도록,
실패/차단/변형/노이즈를 **결정론적으로 처리**한다.

## 0) 상위 문서 연동
- Goal2 Product Package V4의 `04_WebIngest_Determinism_V4`를 상위로 따른다.
- 본 문서는 그 규격을 **확장(현실 failure matrix + replay)** 한다.
- 충돌 시 상위(V4)가 우선.

## 1) Failure Matrix (상태코드 고정)
다음 실패는 silent 처리 금지. 반드시 status_code로 표출:
- RATE_LIMITED
- FETCH_FAILED
- PARSE_FAILED
- PDF_EXTRACT_FAILED
- ROBOTS_BLOCKED
- CAPTCHA_BLOCKED
- CONTENT_EMPTY
- CONTENT_TOO_SHORT
- CONTENT_DUPLICATE
- METADATA_MISSING

## 2) Deterministic Fetch Replay
수집 단계는 “같은 입력 → 같은 출력”을 위해 **Recorded Response Bytes**를 지원해야 한다.
- recorded_response/* 는 **SSOT가 아닌 cache/fixture 영역**이다. (부팅 replay의 진실원천이 아님)
- SSOT에는 recorded bytes 자체가 아니라, 필요한 경우 `source_hash` / `bytes_sha256` / `canonical_text_hash` 같은 **해시/메타만** 저장한다.
- recorded bytes가 유실되어도 시스템은 저장된 Claim로 동작해야 하며, 단 ingest 재실행은 FETCH로 degrade될 수 있다.
- 입력: source_set_id + fetch_window + parser_version + ingest_profile + bindings_hash
- 출력: recorded_response/*.bin + recorded_meta.json
- Gate는 recorded bytes로 replay 실행 시 canonical_text + ClaimBatch 동일성을 요구한다.

## 3) PDF/HTML 표(테이블) 처리 최소 규격
- 표는 “셀 순서”가 결정론적이어야 한다 (row-major)
- 표에서 생성되는 claim은 반드시 `claim_origin = "table"`로 표기
- 표 추출 실패 시 “텍스트만”으로 fallback 하되,
  - fallback 사용 여부를 meta에 기록
  - 동일 입력에서 항상 동일 fallback 경로를 타야 한다

## 4) Metadata 최소 요구
각 source item은 아래 메타 중 최소 3개를 만족해야 VERIFIED 승격 후보가 될 수 있다:
- publisher / organization
- published_at (or last_modified_at)
- author (optional)
- url canonical form
- retrieval_at_utc
누락 시: epistemic state는 최대 PROVISIONAL.

## 5) Gates
- G_ING_00_URL_CANON: URL canonical golden vector
- G_ING_10_FETCH_REPLAY: recorded bytes replay 동일성
- G_ING_20_DOM_STABILITY: HTML cleaning 동일성
- G_ING_30_PDF_TABLE_STABILITY: PDF/table claimization 동일성
- G_ING_40_METADATA_MIN: metadata 최소 요구 충족 규칙
- G_ING_90_DUP_DETECT: 중복 제거 결정론(동일 입력 동일 keep/drop)

