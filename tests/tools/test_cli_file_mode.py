from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_cli_file_mode_compact_generates_report(tmp_path: Path) -> None:
    qfile = tmp_path / "q.txt"
    qfile.write_text("path? (1,1) -> (2,2)\n", encoding="utf-8")

    split_rules = tmp_path / "sr.log"
    out = tmp_path / "r.tsv"

    subprocess.check_call([
        sys.executable, "-m", "tools.make_tmp_split_rules",
        "--out", str(split_rules),
        "--shard", "7",
        "--coords", "1,1", "2,2",
    ])

    r = subprocess.run(
        [
            sys.executable, "-m", "tools.cli",
            "--split-rules", str(split_rules),
            "--replay",
            "--compact",
            "--file", str(qfile),
            "--out", str(out),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    assert r.returncode == 0, r.stdout
    assert out.exists()
    txt = out.read_text(encoding="utf-8")
    assert "reason_detail" in txt
    assert "explain=" not in txt
