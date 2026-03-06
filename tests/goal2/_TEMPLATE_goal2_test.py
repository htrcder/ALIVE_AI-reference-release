from __future__ import annotations

from pathlib import Path

from src.goal1.goal1_paths import Goal1Paths


def make_sandbox_goal1_base(tmp_path: Path) -> Path:
    """
    Goal2 tests MUST NOT depend on real artifacts/goal1.
    Always create sandbox SSOT under tmp_path.
    """
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)

    # ensure SSOT files exist (empty is fine for most tests)
    (base / "zshard_goal1.zbin").touch(exist_ok=True)
    (base / "slots_goal1.log").touch(exist_ok=True)
    (base / "turns_goal1.log").touch(exist_ok=True)
    return base


def test_template__paths_exist(tmp_path: Path):
    base = make_sandbox_goal1_base(tmp_path)
    paths = Goal1Paths(base)

    assert paths.zbin_path.exists()
    assert paths.slots_path.exists()
    assert paths.turns_path.exists()
