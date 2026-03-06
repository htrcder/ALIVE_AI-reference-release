from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert r.returncode == 0, r.stdout


def test_real_report_is_deterministic(tmp_path: Path) -> None:
    # Use the checked-in questions file from repo root
    qfile = Path("real_questions_v1.txt")
    assert qfile.exists(), "real_questions_v1.txt must exist at repo root"

    split_rules = tmp_path / "split_rules.log"
    out1 = tmp_path / "r1.tsv"
    out2 = tmp_path / "r2.tsv"

    # Build temp split rules (no SSOT touch)
    _run([sys.executable, "-m", "tools.auto_cover_from_questions",
          "--questions", str(qfile),
          "--out", str(split_rules)])

    # Generate report twice (replay)
    _run([sys.executable, "-m", "tools.run_questions_file",
          "--file", str(qfile),
          "--split-rules", str(split_rules),
          "--replay",
          "--out", str(out1)])

    _run([sys.executable, "-m", "tools.run_questions_file",
          "--file", str(qfile),
          "--split-rules", str(split_rules),
          "--replay",
          "--out", str(out2)])

    assert out1.read_text(encoding="utf-8") == out2.read_text(encoding="utf-8")
