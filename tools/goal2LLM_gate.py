from __future__ import annotations

import subprocess
import sys


def run(cmd: list[str]) -> int:
    print(f"[RUN] {' '.join(cmd)}")
    return subprocess.call(cmd)


def main() -> int:
    # 1) LLM 관련 gate
    rc = run([sys.executable, "-m", "pytest", "tests/goal2LLM", "-q"])
    if rc != 0:
        print("[FAIL] goal2LLM tests")
        return rc

    # 2) 기존 안정성도 확인(원하면 주석 처리 가능)
    rc = run([sys.executable, "-m", "tools.goal2_gate"])
    if rc != 0:
        print("[FAIL] goal2_gate")
        return rc

    print("[PASS] goal2LLM_gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())