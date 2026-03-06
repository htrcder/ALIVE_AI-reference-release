from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict

from goal1.goal1_paths import Goal1Paths
from goal1.zbin_store import ZBinStore
from phase2.replay_index import SlotsLogReplay


def _clamp01(x: float) -> float:
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x


@dataclass(frozen=True)
class ClaimIndexEntry:
    claim_id: str
    slot: int
    off: int
    score: float  # Epistemic score: confidence clamped to [0.0, 1.0]


def build_claim_index_readonly(base: Path) -> Dict[str, ClaimIndexEntry]:
    """
    Read-only Index Builder.

    Epistemic Lock:
    - score == confidence
    - confidence is clamped to [0.0, 1.0]
    - if confidence missing/invalid -> 1.0

    결정론:
    - slot 정렬 순회
    - 동일 claim_id 다중 발생 시 slot 작은 것 채택
    - 결과 dict는 claim_id 정렬로 재구성
    """
    base = Path(base)
    paths = Goal1Paths(base)

    idx = SlotsLogReplay(paths.slots_path).replay()
    zbin = ZBinStore(paths.zbin_path)

    out: Dict[str, ClaimIndexEntry] = {}

    for slot in sorted(idx.slot_to_offset.keys()):
        off = idx.slot_to_offset[slot]
        obj = zbin.read_obj_at_offset(off)
        if not obj:
            continue
        if obj.get("kind") != "G2_CLAIM_V1":
            continue

        claim = obj.get("claim") or {}
        cid = claim.get("id")
        if not isinstance(cid, str) or not cid:
            continue

        conf = claim.get("confidence", 1.0)
        if not isinstance(conf, (int, float)):
            conf = 1.0
        score = _clamp01(float(conf))

        cand = ClaimIndexEntry(claim_id=cid, slot=int(slot), off=int(off), score=score)
        prev = out.get(cid)
        if prev is None or cand.slot < prev.slot:
            out[cid] = cand

    out_sorted: Dict[str, ClaimIndexEntry] = {}
    for cid in sorted(out.keys()):
        out_sorted[cid] = out[cid]
    return out_sorted


# --- compatibility aliases (do not remove) ---
def build_claim_index(base: Path):
    return build_claim_index_readonly(base)
