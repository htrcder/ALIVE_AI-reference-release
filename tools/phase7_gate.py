from __future__ import annotations

import subprocess
import sys

PHASE7_TESTS = [
    "tests/phase7/test_kernel_respond_cycle.py",
    "tests/phase7/test_kernel_tick_invariance.py",
    "tests/phase7/test_kernel_maint_cycle.py",
    "tests/phase7/test_kernel_goal_cycle.py",
    "tests/phase7/test_kernel_governance_priority.py",

]


def run():
    for t in PHASE7_TESTS:
        print(f"[RUN] {t}")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", t],
            check=False,
        )
        if result.returncode != 0:
            print(f"[FAIL] {t}")
            sys.exit(1)

    print("[OK] Phase7 Gate PASSED")


if __name__ == "__main__":
    run()
