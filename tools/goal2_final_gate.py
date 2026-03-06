import argparse
import os
import subprocess
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--seed",
        default="",
        help="If empty, uses env ALIVE_SEED; if still empty, uses 'CI_DEFAULT'.",
    )
    ap.add_argument(
        "--assume-full-gate",
        action="store_true",
        help="If set, do NOT re-run run_goal2_full_gate. Only verify artifacts via checker.",
    )
    args = ap.parse_args(argv)

    print("[OK] goal2_final_gate scaffold")

    # 🔒 pytest 안에서 실행될 때는 전체 gate 재호출 금지
    if os.getenv("ALIVE_IN_PYTEST") == "1":
        print("[SKIP] run_goal2_full_gate inside pytest")
        return 0

    env = dict(os.environ)
    seed = str(args.seed or env.get("ALIVE_SEED", "")).strip()
    if not seed:
        seed = "CI_DEFAULT"
    env["ALIVE_SEED"] = seed

    if args.assume_full_gate:
        # 이미 run_goal2_full_gate를 돌렸다고 가정하고,
        # artifacts + manifest가 seed 포함해서 정상인지 checker로만 확인
        subprocess.check_call([sys.executable, "tools/checker.py"], env=env)
        print("[PASS] goal2_final_gate (assume_full_gate)")
        return 0

    subprocess.check_call(
        [sys.executable, "-m", "tools.run_goal2_full_gate", "--seed", seed],
        env=env,
    )
    print("[PASS] goal2_final_gate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())