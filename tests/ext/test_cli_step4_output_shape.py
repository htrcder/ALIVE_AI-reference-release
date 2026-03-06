from __future__ import annotations

import subprocess
import sys


def test_cli_prints_single_line_response_stdout() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "hello"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0
    out = r.stdout.strip()
    # 최소 고정: 응답은 1줄 문자열이며 OK(...) 또는 UNKNOWN:...
    assert "\n" not in out
    assert out.startswith("OK(") or out.startswith("UNKNOWN:")


def test_cli_debug_writes_to_stderr_only() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "--debug", "hello"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0
    assert r.stdout.strip()  # 응답은 stdout에
    assert "[debug] reasoner_entry=" in r.stderr
