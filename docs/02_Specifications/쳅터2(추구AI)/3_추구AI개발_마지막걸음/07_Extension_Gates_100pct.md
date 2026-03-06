# 07) 100% Extension Gates Pack (V4 Addendum)

본 Gate는 Goal1/기존 Goal2 Gate를 **수정하지 않고 추가**한다.
파일 위치/실행 방식은 자유이나, 아래 PASS 조건을 만족해야 한다.

## A. Evalset
- G_EVAL_* 전부 PASS

## B. Ingest
- G_ING_* 전부 PASS

## C. Epistemic
- G_EPI_* 전부 PASS

## D. Self‑Question
- G_SQ_* 전부 PASS

## E. Runtime
- G_RUN_* 전부 PASS

## F. Answer policy
- G_ANS_* 전부 PASS

## Global hard abort
아래는 발견 즉시 ABORT:
- Goal1 SSOT 경로/의미 변경
- append-only 위반(기존 로그 rewrite)
- safe-write 위반(부분 손상 허용)
- strict-json banned key 통과
- replay mismatch 무시

