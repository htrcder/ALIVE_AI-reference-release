# tools/phase6_gate.py
from __future__ import annotations

import subprocess
import sys

PHASE6_TESTS = [
    "tests/phase6/test_split_rules_ssot.py",
    "tests/phase6/test_coordinate_immutability.py",
    "tests/phase6/test_no_virtualedge_persist.py",
    "tests/phase6/test_split_rules_priority.py",
    "tests/phase6/test_split_rules_append_only.py",
    "tests/phase6/test_shard_router_uses_split_rules_ssot.py",
]


def run():
    for t in PHASE6_TESTS:
        print(f"[RUN] {t}")
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", t],
            check=False,
        )
        if result.returncode != 0:
            print(f"[FAIL] {t}")
            sys.exit(1)

    print("[OK] Phase6 Gate PASSED")


if __name__ == "__main__":
    run()
