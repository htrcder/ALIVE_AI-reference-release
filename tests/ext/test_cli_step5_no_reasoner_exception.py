from __future__ import annotations

import subprocess
import sys


def test_cli_no_reasoner_exception_on_plain_text() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "hello"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0
    out = r.stdout.strip()
    # 최소: 예외 폴백 문자열이 나오면 안 됨
    assert "REASONER_EXCEPTION" not in out
    # 여전히 UNKNOWN/OK 형식은 허용
    assert out.startswith("OK(") or out.startswith("UNKNOWN:")
