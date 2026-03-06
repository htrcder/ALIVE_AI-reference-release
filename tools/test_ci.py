# ALIVE_AI/tools/test_ci.py
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ART = Path("artifacts")
JUNIT = ART / "junit.xml"
REPORT = ART / "pytest-report.json"
COV = ART / "coverage.xml"
SEED_TXT = ART / "seed.txt"


def _run(cmd: list[str], *, env: dict[str, str]) -> int:
    print("[run]", " ".join(cmd))
    return subprocess.call(cmd, shell=False, env=env)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", required=True, help="challenge-response seed (required by Constitution v3)")
    args = ap.parse_args(argv)

    seed = str(args.seed).strip()
    if not seed:
        print("[FAIL] empty seed")
        return 2

    ART.mkdir(parents=True, exist_ok=True)

    # 1) seed를 아티팩트로 남긴다(해시 대상)
    SEED_TXT.write_text(seed + "\n", encoding="utf-8")

    # 2) subprocess pytest에 seed를 환경변수로 전달 (테스트 자체 의미론은 바꾸지 않음)
    env = dict(os.environ)
    env["ALIVE_SEED"] = seed

    # 3) pytest 실행 + 3종 아티팩트 생성
    code = _run(
        [
            sys.executable, "-m", "pytest",
            "-q",
            f"--junitxml={JUNIT}",
            "--json-report",
            f"--json-report-file={REPORT}",
            "--cov=.",
            f"--cov-report=xml:{COV}",
        ],
        env=env,
    )
    if code != 0:
        return int(code)

    # 4) pytest-report.json에 seed를 “기록” (헌법 v3 제5조)
    try:
        data = json.loads(REPORT.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            meta = data.get("alive_meta")
            if not isinstance(meta, dict):
                meta = {}
            meta["seed"] = seed
            data["alive_meta"] = meta
            REPORT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        print(f"[FAIL] cannot stamp seed into pytest-report.json: {e}")
        return 3

    # 5) manifest 생성 (manifest_gen.py는 ALIVE_SEED를 읽어 meta.seed로 기록해야 함)
    code = _run([sys.executable, "tools/manifest_gen.py"], env=env)
    if code != 0:
        return int(code)

    # 6) 무결성 검증
    code = _run([sys.executable, "tools/checker.py"], env=env)
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
