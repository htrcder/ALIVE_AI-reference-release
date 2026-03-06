import subprocess
import sys

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def test_phase5_sweep_ok():
    cmd = [sys.executable, "-u", "tools/phase5_gate.py", "--mode", "sweep", "--seed", "1337"]
    rc, out = run(cmd)
    assert rc == 0, out
    assert "[SWEEP] running n=100000" in out
    assert "[OK] phase5_gate determinism verified n=100000" in out
