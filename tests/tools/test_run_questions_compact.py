from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def test_run_questions_compact_drops_explain_and_p4(tmp_path: Path) -> None:
    q = tmp_path / "q.txt"
    q.write_text("path? (1,1) -> (2,2)\n", encoding="utf-8")

    split_rules = tmp_path / "sr.log"
    out = tmp_path / "r.tsv"

    subprocess.check_call([
        sys.executable, "-m", "tools.auto_cover_from_questions",
        "--questions", str(q),
        "--out", str(split_rules),
    ])

    subprocess.check_call([
        sys.executable, "-m", "tools.run_questions_file",
        "--file", str(q),
        "--split-rules", str(split_rules),
        "--replay",
        "--compact",
        "--out", str(out),
    ])

    txt = out.read_text(encoding="utf-8")
    assert ";explain=" not in txt
    assert ";p4=" not in txt
    assert "shard_s=" in txt
