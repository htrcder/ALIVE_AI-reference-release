from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

from src.goal1.goal1_paths import Goal1Paths
from src.goal1.safe_append import safe_append_line
from src.goal1.zbin_store import ZBinStore
from src.phase2.replay_index import SlotsLogReplay

from src.goal2.claim_schema import ClaimPayload, validate_claim_payload_size
from src.goal2.commit.write_validator import validate_goal2_write


@dataclass(frozen=True)
class CommitOK:
    wrote_count: int
    first_slot: int
    last_slot: int


def _det_json_line(obj: Dict[str, Any]) -> str:
    # slots.log는 JSONL이며 Goal1 ingest_v1와 동일하게 sort_keys+compact로 고정
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def commit_payloads_via_goal1_zbin_slots(
    *,
    goal1_base_dir: Path,
    payloads: List[ClaimPayload],
) -> CommitOK:
    """
    Goal2 L3 Commit (sandbox-safe):
    - ZBinStore.append_obj()로 프레이밍 append (Goal1 방식)
    - slots_goal1.log에는 {"t":"PUT","slot":<int>,"off":<int>} JSONL append (Phase2 replay 포맷)
    - slot 번호는 SlotsLogReplay(paths.slots_path).replay() 길이 + 1부터 증가 (Goal1 ingest_v1 규칙)
    """
    base = Path(goal1_base_dir)
    paths = Goal1Paths(base)

    # Ensure dirs/files exist
    paths.zbin_path.parent.mkdir(parents=True, exist_ok=True)
    paths.zbin_path.touch(exist_ok=True)
    paths.slots_path.touch(exist_ok=True)

    # Hard gates before write attempt
    for p in payloads:
        validate_goal2_write(p)
        validate_claim_payload_size(p)

    # Next slot = replay length + 1 (Goal1 ingest_v1 규칙)
    idx = SlotsLogReplay(paths.slots_path).replay()
    next_slot = len(idx.slot_to_offset) + 1

    zbin = ZBinStore(paths.zbin_path)

    first_slot = next_slot
    wrote = 0

    for p in payloads:
        slot = next_slot
        next_slot += 1

        # zbin payload shape: Goal2 claim record (minimal, no blob)
        rec: Dict[str, Any] = {
            "t": "GOAL2_CLAIM",
            "slot": slot,
            "claim": p,  # ClaimPayload (already validated)
        }

        off = zbin.append_obj(rec)

        # slots.log append (Phase2 SlotsLogReplay format)
        line = _det_json_line({"t": "PUT", "slot": slot, "off": off})
        safe_append_line(paths.slots_path, line)

        wrote += 1

    return CommitOK(wrote_count=wrote, first_slot=first_slot, last_slot=next_slot - 1)
