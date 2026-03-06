from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from goal1.goal1_paths import Goal1Paths
from goal1.ingest_v1 import _safe_append_line
from goal1.zbin_store import ZBinStore
from phase2.replay_index import SlotsLogReplay


def ssot_append_goal2(base: Path, claims: List[Dict]) -> int:
    """
    Goal2 Step4-C: REAL SSOT append.

    - payload SSOT: zshard_goal1.zbin (append_obj)
    - history SSOT: slots_goal1.log  (t="PUT", slot->off)
    - replay: SlotsLogReplay.replay()로 복원 가능해야 한다.

    Gate가 요구하는 최소 입력:
      - {"id": <str>, "confidence": <number>}
    옵션 입력:
      - text (없으면 "")
      - recheck_days (없으면 0)
    """
    base = Path(base)
    paths = Goal1Paths(base)
    zbin = ZBinStore(paths.zbin_path)

    idx = SlotsLogReplay(paths.slots_path).replay()
    next_slot = len(idx.slot_to_offset) + 1

    appended = 0
    for c in claims:
        slot = next_slot + appended

        cid = c.get("id")
        if not isinstance(cid, str) or not cid:
            raise ValueError("claim must include non-empty string 'id'")

        conf = c.get("confidence", 1.0)
        if not isinstance(conf, (int, float)):
            raise ValueError("claim 'confidence' must be int/float")

        text = c.get("text", "")
        if text is None:
            text = ""
        if not isinstance(text, str):
            raise ValueError("claim 'text' must be str when provided")

        recheck_days = c.get("recheck_days", 0)
        if recheck_days is None:
            recheck_days = 0
        if not isinstance(recheck_days, int):
            raise ValueError("claim 'recheck_days' must be int when provided")

        obj = {
            "kind": "G2_CLAIM_V1",
            "slot": slot,
            "claim": {
                "id": cid,
                "text": text,
                "confidence": float(conf),
                "recheck_days": int(recheck_days),
            },
        }
        off = zbin.append_obj(obj)

        rec = {"t": "PUT", "slot": slot, "off": off}
        _safe_append_line(
            paths.slots_path,
            json.dumps(rec, sort_keys=True, separators=(",", ":")),
        )

        appended += 1

    return appended
