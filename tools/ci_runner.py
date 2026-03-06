import subprocess
import sys
from pathlib import Path

ART = Path("artifacts")
ART.mkdir(exist_ok=True)

def run(cmd: list[str]) -> int:
    print("[run]", " ".join(cmd))
    return subprocess.call(cmd, shell=False)

def main() -> int:
    junit = ART / "junit.xml"
    report = ART / "pytest-report.json"
    cov = ART / "coverage.xml"

    # 1) pytest 실행 + 3종 생성
    code = run([
        sys.executable, "-m", "pytest",
        "-q",
        f"--junitxml={junit}",
        "--json-report",
        f"--json-report-file={report}",
        "--cov=.",
        f"--cov-report=xml:{cov}",
    ])
    if code != 0:
        return code

    # 2) manifest 생성 (+ manifest.sha256)
    code = run([sys.executable, "tools/manifest_gen.py"])
    if code != 0:
        return code

    # 3) 무결성 검증
    code = run([sys.executable, "tools/checker.py"])
    return code

if __name__ == "__main__":
    raise SystemExit(main())
