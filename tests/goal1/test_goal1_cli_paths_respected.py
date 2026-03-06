from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_goal1_cli_ingest_and_ask_respect_paths(tmp_path: Path) -> None:
    slots = tmp_path / "slots_session.log"
    turns = tmp_path / "turns_session.log"

    export = {
        "nodes": [],
        "edges": [],
        "meta": {
            "search_depth": 0,
            "shard_origin": "goal1",
            "timestamp": 0,
        },
    }

    # INGEST to session paths
    p1 = subprocess.run(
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
    assert p1.returncode == 0
    assert slots.exists()

    # ASK should now see at least 1 key
    p2 = subprocess.run(
        [
            sys.executable, "-m", "tools.goal1_cli",
            "--mode", "ASK",
            "--text", "hello",
            "--slots-path", str(slots),
            "--turns-path", str(turns),
        ],
        capture_output=True,
        text=True,
    )
    assert p2.returncode == 0
    assert "KNOWN_KEYS(2):" in p2.stdout
