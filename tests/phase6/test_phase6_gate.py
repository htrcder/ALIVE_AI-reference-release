# tools/phase6_gate.py
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


PHASE6_TESTS = [
    "tests/phase6/test_split_rules_ssot.py",
    "tests/phase6/test_coordinate_immutability.py",
    "tests/phase6/test_no_virtualedge_persist.py",
]


def run(cmd: list[str]) -> int:
    p = subprocess.run(cmd)
    return int(p.returncode)


def main() -> int:
    root = Path(".")
    if not (root / "split_rules.log").exists():
        # split_rules.log는 SSOT 전제. 없으면 즉시 FAIL로 취급.
        print("[FAIL] split_rules.log missing")
        return 2

    # phase6 핵심만 먼저
    for t in PHASE6_TESTS:
        rc = run([sys.executable, "-m", "pytest", "-q", t])
        if rc != 0:
            print(f"[FAIL] {t}")
            return rc

    print("[OK] phase6_gate core invariants verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
