from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.goal1.ingest_v1 import _safe_append_line
from src.goal1.zbin_store import ZBinStore
from src.phase2.replay_index import SlotsLogReplay
from src.goal2LLM.subjective_paths import Goal3SubjectivePaths  # 이름은 그대로여도 OK


# --------- Data shapes (minimal, deterministic) ---------

@dataclass(frozen=True)
class SubjectiveHit:
    slot_id: int
    user_id: str
    kind: str
    topic: str
    statement: str
    polarity: str
    confidence_milli: int

    def to_json(self) -> Dict[str, Any]:
        return {
            "t": "SUBJECTIVE_HIT",
            "v": 1,
            "user_id": self.user_id,
            "kind": self.kind,
            "topic": self.topic,
            "statement": self.statement,
            "polarity": self.polarity,
            "confidence_milli": self.confidence_milli,
            "ref": {"slot_id": self.slot_id},
        }


def _norm_user_id(user_id: Optional[str]) -> str:
    if not user_id:
        return "USER_LOCAL_DEFAULT"
    return str(user_id)


def _clamp_confidence_milli(x: int) -> int:
    if x < 0:
        return 0
    if x > 1000:
        return 1000
    return x


# --------- Write (explicit intent only) ---------

def put_subjective_claim(
    *,
    base: Path,
    statement: str,
    topic: str,
    kind: str = "PREFERENCE",
    polarity: str = "UNKNOWN",
    confidence_milli: int = 1000,
    user_id: Optional[str] = None,
    input_ref: str = "manual",
) -> int:
    """
    SML write: append-only.
    NOTE: 호출자가 '명시적 remember'를 이미 판정한 뒤에만 호출해야 한다.
    Returns: appended slot_id
    """
    base = Path(base)
    paths = Goal3SubjectivePaths(base)
    zbin = ZBinStore(paths.zbin_path)

    # Deterministic next slot
    idx = SlotsLogReplay(paths.slots_path).replay()
    slot = len(idx.slot_to_offset) + 1

    uid = _norm_user_id(user_id)
    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("statement must be non-empty string")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic must be non-empty string")

    k = str(kind)
    p = str(polarity)
    cm = _clamp_confidence_milli(int(confidence_milli))

    payload = {
        "t": "SUBJECTIVE_CLAIM",
        "v": 1,
        "slot": slot,
        "user": {"id": uid},
        "kind": k,
        "topic": topic.strip(),
        "statement": statement.strip(),
        "polarity": p,
        "confidence_milli": cm,
        # Determinism: 시간은 저장하지 않고 slot을 시간 대용(단조 증가)
        "time": {"declared_at_utc": ""},
        "source": {"mode": "USER_DECLARED", "input_ref": str(input_ref)},
    }

    off = zbin.append_obj(payload)

    rec = {"t": "PUT", "slot": slot, "off": off}
    _safe_append_line(paths.slots_path, json.dumps(rec, sort_keys=True, separators=(",", ":")))
    return slot


# --------- Read / Query ---------

def get_subjective_hit_by_slot(*, base: Path, slot_id: int) -> Optional[SubjectiveHit]:
    base = Path(base)
    paths = Goal3SubjectivePaths(base)
    idx = SlotsLogReplay(paths.slots_path).replay()
    off = idx.get_offset(int(slot_id))
    if off is None:
        return None
    zbin = ZBinStore(paths.zbin_path)
    obj = zbin.read_obj_at_offset(off)
    if not obj:
        return None
    if obj.get("t") != "SUBJECTIVE_CLAIM":
        return None
    uid = obj.get("user", {}).get("id", "USER_LOCAL_DEFAULT")
    return SubjectiveHit(
        slot_id=int(obj.get("slot", slot_id)),
        user_id=str(uid),
        kind=str(obj.get("kind", "PREFERENCE")),
        topic=str(obj.get("topic", "")),
        statement=str(obj.get("statement", "")),
        polarity=str(obj.get("polarity", "UNKNOWN")),
        confidence_milli=int(obj.get("confidence_milli", 0)),
    )


def get_subjective_hits(
    *,
    base: Path,
    query: str,
    user_id: Optional[str] = None,
    limit: int = 10,
) -> List[SubjectiveHit]:
    """
    Deterministic retrieval:
    - slot_id ascending (== declared order)
    - simple substring match in topic/statement
    """
    base = Path(base)
    paths = Goal3SubjectivePaths(base)
    uid = _norm_user_id(user_id)
    q = (query or "").strip().lower()

    idx = SlotsLogReplay(paths.slots_path).replay()
    zbin = ZBinStore(paths.zbin_path)

    hits: List[SubjectiveHit] = []
    for slot_id in sorted(idx.slot_to_offset.keys()):
        if len(hits) >= int(limit):
            break
        off = idx.slot_to_offset[slot_id]
        obj = zbin.read_obj_at_offset(off)
        if not obj or obj.get("t") != "SUBJECTIVE_CLAIM":
            continue
        if str(obj.get("user", {}).get("id", "USER_LOCAL_DEFAULT")) != uid:
            continue

        topic = str(obj.get("topic", ""))
        statement = str(obj.get("statement", ""))
        if q:
            if (q not in topic.lower()) and (q not in statement.lower()):
                continue

        hit = get_subjective_hit_by_slot(base=base, slot_id=slot_id)
        if hit:
            hits.append(hit)

    return hits