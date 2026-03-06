from __future__ import annotations

from pathlib import Path

# Goal1 전용 SSOT 경로 (기존 Phase1~8 SSOT와 절대 공유 금지)
GOAL1_DIR = Path("artifacts") / "goal1"

ZSHARD_PATH = GOAL1_DIR / "zshard_goal1.zbin"
SLOTS_PATH  = GOAL1_DIR / "slots_goal1.log"
TURNS_PATH  = GOAL1_DIR / "turns_goal1.log"
META_SUMMARY_KEY = "export_meta_summary"
