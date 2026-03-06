from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _run_cli(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(
        [sys.executable, "-m", "tools.cli", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return int(p.returncode), (p.stdout or "")


def test_cli_remember_and_mem_roundtrip(tmp_path: Path) -> None:
    base = tmp_path / "ssot"

    rc, out = _run_cli([
        "--base", str(base),
        "/remember",
        "topic=bananas",
        "statement=I like bananas.",
    ])
    assert rc == 0
    assert "OK: remembered slot=" in out
    assert "[[MEM:" in out

    rc2, out2 = _run_cli([
        "--base", str(base),
        "/mem",
        "q=bananas",
    ])
    assert rc2 == 0
    assert "SUBJECTIVE:" in out2
    assert "I like bananas." in out2
    assert "OK: hits=" in out2


def test_cli_remember_replay_is_forbidden(tmp_path: Path) -> None:
    base = tmp_path / "ssot"
    rc, out = _run_cli([
        "--replay",
        "--base", str(base),
        "/remember",
        "topic=bananas",
        "statement=I like bananas.",
    ])
    assert rc == 0
    assert out.strip() == "UNKNOWN:REPLAY_WRITE_FORBIDDEN"