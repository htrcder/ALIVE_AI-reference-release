import subprocess
import sys
import re

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr

def test_phase5_perf_cap_100k_under_2s():
    # windows/CI 변동 고려해 2.0s로 상한 (현재 0.75s라 여유 있음)
    cmd = [sys.executable, "-u", "tools/phase5_gate.py", "--mode", "stability", "--n", "100000", "--seed", "1337"]
    rc, out = run(cmd)
    assert rc == 0, out
    m = re.search(r"seconds=([0-9]+\.[0-9]+)", out)
    assert m, out
    secs = float(m.group(1))
    assert secs <= 2.0, f"too slow: {secs}\n{out}"
