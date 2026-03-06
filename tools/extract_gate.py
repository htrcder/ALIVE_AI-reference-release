from __future__ import annotations

import sys

from src.extract import extract
from src.runtime.llm_client import validate_exportv5, AbortError


def _fail(msg: str) -> None:
    print(f"[FAIL] {msg}")
    raise SystemExit(1)


def _ok(msg: str) -> None:
    print(f"[OK] {msg}")


def gate_extract_deterministic() -> None:
    # 1) 동일 입력 동일 출력
    a = extract("hello world")
    b = extract("hello world")
    if a != b:
        _fail("extract deterministic: same input != same output")
    _ok("extract deterministic: same input == same output")

    # 2) ExportV5 형태/strict-json 검증
    try:
        validate_exportv5(a)
    except AbortError as e:
        _fail(f"extract output is not valid ExportV5: {e}")
    _ok("extract output: valid ExportV5")

    if set(a.get("meta", {}).keys()) != {"timestamp", "shard_origin", "search_depth"}:
        _fail("extract output: meta keys drifted")
    _ok("extract output: meta keys fixed")

    # 3) 원문 텍스트 직접 저장 금지(최소 체크)
    out = extract("secret text")
    if "secret text" in str(out):
        _fail("extract: raw text leaked into output")
    _ok("extract: no raw text stored")


def main() -> None:
    gate_extract_deterministic()
    print("[PASS] extract_gate")


if __name__ == "__main__":
    main()
