from __future__ import annotations

import subprocess
import sys


def test_cli_probe_is_hard_bound_to_phase8_entry() -> None:
    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "--probe"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0
    assert r.stdout.strip() == "reasoner_entry=src.phase8.real_reasoner.answer_with_phase4"
