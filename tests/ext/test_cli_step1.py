from __future__ import annotations

import subprocess
import sys


def _run(args):
    return subprocess.run([sys.executable, "-m", "tools.cli", *args], capture_output=True, text=True)


def test_cli_empty_question() -> None:
    r = _run([])
    assert r.returncode != 0
    assert "UNKNOWN:EMPTY_QUESTION" in r.stdout


def test_cli_basic_runs_and_prints() -> None:
    r = _run(["hello"])
    assert r.returncode == 0
    # 최소 보장: OK(...) 또는 UNKNOWN:...
    out = r.stdout.strip()
    assert out.startswith("OK(") or out.startswith("UNKNOWN:")


def test_cli_replay_mode_still_runs() -> None:
    r = _run(["--replay", "hello"])
    assert r.returncode == 0
    out = r.stdout.strip()
    assert out.startswith("OK(") or out.startswith("UNKNOWN:")
