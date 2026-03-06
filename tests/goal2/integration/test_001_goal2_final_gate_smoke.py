from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def test_goal3_gate_runs():
    """
    Goal3 gate smoke:
    - MUST finish quickly (no hanging)
    - MUST print something useful on failure
    """
    root = Path(__file__).resolve().parents[3]
    env = os.environ.copy()

    # (옵션) gate가 내부에서 네트워크/대기류를 하더라도, 테스트는 무조건 끊어주기
    # goal3_gate 쪽에서 이 값을 존중하게 만들면 더 좋음.
    env.setdefault("ALIVE_GATE_TIMEOUT_SEC", "30")
    env.setdefault("ALIVE_IN_PYTEST", "1")

    cmd = [sys.executable, "-u", "-m", "tools.goal2_final_gate"]
    proc = subprocess.run(
        cmd,
        cwd=str(root),
        env=env,
        text=True,
        capture_output=True,
        timeout=30,  # <- 여기서 “멈춤”을 강제로 끊는다
    )

    if proc.stdout:
        print("\n--- goal2_final_gate stdout ---\n", proc.stdout, sep="")
    if proc.stderr:
        print("\n--- goal2_final_gate stderr ---\n", proc.stderr, sep="")

    assert proc.returncode == 0, f"goal2_final_gate failed rc={proc.returncode}"