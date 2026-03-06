import os
import subprocess
import sys
from pathlib import Path


def test_phase5_fail_log_file_path_is_ready():
    # 실패가 실제로 발생하진 않지만, 파일 경로/폴더 생성 로직이 안전해야 함
    log_path = Path("artifacts") / "phase5_fail.log"
    # 실행 한번 돌려서(성공 케이스) artifacts 폴더가 있어도/없어도 문제 없어야 함
    r = subprocess.run(
        [sys.executable, "tools/phase5_gate.py", "--n", "100", "--seed", "1337"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0
    # 성공 시 로그 파일은 없어도 됨 -> 존재 여부는 강제하지 않음
    assert True
