from __future__ import annotations

import subprocess
import sys
import time


def main() -> int:
    t0 = time.perf_counter()

    cmd = [sys.executable, "-m", "pytest", "-q", "tests/goal1", "-k", "test_v4_"]
    p = subprocess.run(cmd)

    dt = time.perf_counter() - t0
    if p.returncode != 0:
        print(f"[FAIL] {' '.join(cmd)}")
        return p.returncode

    print(f"[PASS] goal1_v4_gate ({dt:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
