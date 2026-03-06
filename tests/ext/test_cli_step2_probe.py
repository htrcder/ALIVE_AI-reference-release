from __future__ import annotations

import subprocess
import sys


def test_cli_probe_prints_reasoner_entry() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "--probe"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0
    out = r.stdout.strip()
    assert out.startswith("reasoner_entry=")
    # 최소 고정: 값이 뭐든(없으면 NO_REASONER_ENTRY) 형식은 고정돼야 함
    assert len(out.split("=", 1)[1]) > 0
