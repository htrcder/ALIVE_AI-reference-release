import subprocess
import sys


def test_phase5_gate_script_runs():
    r = subprocess.run(
        [sys.executable, "tools/phase5_gate.py", "--n", "1000", "--seed", "1337"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0
    assert "[OK]" in r.stdout
    assert "seconds=" in r.stdout

