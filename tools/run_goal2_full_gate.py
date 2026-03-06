# tools/run_goal2_full_gate.py
from __future__ import annotations

import argparse
import os
import subprocess
import sys


def _run(cmd: list[str], *, env: dict[str, str]) -> int:
    print(f"[RUN] {' '.join(cmd)}")
    return subprocess.call(cmd, shell=False, env=env)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--seed",
        default="",
        help="Constitution v3 seed. If empty, uses env ALIVE_SEED; if still empty, uses 'CI_DEFAULT'.",
    )
    args = ap.parse_args(argv)

    env = dict(os.environ)

    seed = str(args.seed or env.get("ALIVE_SEED", "")).strip()
    if not seed:
        seed = "CI_DEFAULT"
    env["ALIVE_SEED"] = seed

    # 0) Constitution v3 증빙 체인(=pytest + artifacts + manifest + checker)
    rc = _run([sys.executable, "-m", "tools.test_ci", "--seed", seed], env=env)
    if rc != 0:
        print("[FAIL] test_ci (Constitution v3 artifacts/manifest/checker)")
        return rc

    # 1) Phase8 gate (existing invariant lock)
    rc = _run([sys.executable, "-m", "tools.phase8_gate"], env=env)
    if rc != 0:
        print("[FAIL] phase8_gate")
        return rc

    # 2) Goal2 V4 Addendum gate
    rc = _run([sys.executable, "-m", "tools.goal2_v4_gate"], env=env)
    if rc != 0:
        print("[FAIL] goal2_v4_gate")
        return rc

    print("[PASS] run_goal2_full_gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())