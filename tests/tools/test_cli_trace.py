from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test_cli_trace_does_not_crash(tmp_path: Path) -> None:
    split_rules = tmp_path / "sr.log"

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
            "--trace",
            "path? (1,1) -> (2,2)",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    assert r.returncode == 0, (r.stdout + "\n" + r.stderr)
    assert "OK(ts=" in r.stdout
    assert "[trace]" in r.stderr
