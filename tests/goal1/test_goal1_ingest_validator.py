from __future__ import annotations

import pytest
from pathlib import Path

from src.goal1.ingest import ingest_export


def test_ingest_rejects_invalid_export() -> None:
    bad = {"illegal": "schema"}

    with pytest.raises(Exception):
        ingest_export(bad)
