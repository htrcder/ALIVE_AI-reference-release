from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_goal1_cli_ingest_ok_minimal(tmp_path: Path) -> None:
    slots = tmp_path / "slots_goal1.log"
    turns = tmp_path / "turns_goal1.log"

    export = {
        "nodes": [],
        "edges": [],
        "meta": {
            "search_depth": 0,
            "shard_origin": "goal1",
            "timestamp": 0,
        },
    }

    p = subprocess.run(
        [
            sys.executable, "-m", "tools.goal1_cli",
            "--mode", "INGEST",
            "--export-json", json.dumps(export),
            "--slots-path", str(slots),
            "--turns-path", str(turns),
        ],
        capture_output=True,
        text=True,
    )

    assert p.returncode == 0
    out = p.stdout.strip()
    assert len(out) == 64
    assert slots.exists()
