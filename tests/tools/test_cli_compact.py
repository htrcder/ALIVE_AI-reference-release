from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_cli_compact_drops_explain(tmp_path: Path) -> None:
    # build split rules that routes both coords to same shard
    q = "path? (1,1) -> (2,2)"
    split_rules = tmp_path / "sr.log"

    subprocess.check_call([
        sys.executable, "-m", "tools.make_tmp_split_rules",
        "--out", str(split_rules),
        "--shard", "7",
        "--coords", "1,1", "2,2",
    ])

    r = subprocess.run(
        [sys.executable, "-m", "tools.cli", "--split-rules", str(split_rules), "--compact", q],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    assert r.returncode == 0, r.stdout
    assert r.stdout.startswith("OK(ts="), r.stdout
    assert "explain=" not in r.stdout
