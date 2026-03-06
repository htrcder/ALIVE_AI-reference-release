from __future__ import annotations

import subprocess
import sys


def test_goal1_cli_10turn_determinism() -> None:
    # 같은 질문을 10번 던져도 출력이 같아야 함(결정론)
    outs = []
    for _ in range(10):
        p = subprocess.run(
            [sys.executable, "-m", "tools.goal1_cli", "--mode", "ASK", "--text", "hello"],
            capture_output=True,
            text=True,
        )
        assert p.returncode == 0
        outs.append(p.stdout.strip())

    assert len(set(outs)) == 1
