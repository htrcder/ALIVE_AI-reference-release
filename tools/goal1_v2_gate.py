from __future__ import annotations

import sys
import subprocess
import time


def run(cmd: list[str]) -> int:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        print("[FAIL]", " ".join(cmd))
        print(p.stdout)
        print(p.stderr, file=sys.stderr)
    return p.returncode


def main() -> int:
    t0 = time.perf_counter()

    # Goal1 V2 Gate = goal1 테스트 전체
    rc = run([sys.executable, "-m", "pytest", "-q", "tests/goal1"])
    if rc != 0:
        return 1

    dt = time.perf_counter() - t0
    print(f"[PASS] goal1_v2_gate ({dt:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
