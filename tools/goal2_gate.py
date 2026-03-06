from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> int:
    print(f"[RUN] {' '.join(cmd)}")
    return subprocess.call(cmd)


def main() -> int:
    # 1) Goal2 빠른 테스트만
    rc = run([sys.executable, "-m", "pytest", "tests/goal2", "-q"])
    if rc != 0:
        print("[FAIL] goal2 tests")
        return rc

    # 2) (선택) Phase8 gate는 필요할 때만 켜도 되는데,
    #    오늘은 안정성 확인 겸 한 번 같이 묶어두는 것도 OK.
    #    너무 느리면 이 블록은 주석 처리하고, 주 1회만 돌려도 됨.
    rc = run([sys.executable, "-m", "tools.phase8_gate"])
    if rc != 0:
        print("[FAIL] phase8_gate")
        return rc

    print("[PASS] goal2_gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
