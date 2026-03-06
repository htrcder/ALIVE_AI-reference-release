from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Union

from src.goal1.goal1_paths import Goal1Paths
from src.goal1.zbin_store import ZBinStore
from phase2.replay_index import SlotsLogReplay



def _det_json(obj: Dict[str, Any]) -> bytes:
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return s.encode("utf-8")


def _sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _safe_append_line(path: Path, line: str) -> None:
    """
    append-only + fsync(file)
    dir_fsync??Windows?먯꽌 遺덉븞?뺥븯誘濡?V3?먯꽌??skip(寃곗젙濡??뚯뒪???덉젙 ?곗꽑).
    """
    if "\n" in line or "\r" in line:
        raise ValueError("newline not allowed in append line")

    path.parent.mkdir(parents=True, exist_ok=True)
    data = (line + "\n").encode("utf-8")

    with open(path, "ab") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


@dataclass(frozen=True)
class IngestOK:
    slot: int
    off: int
    export_hash: str


@dataclass(frozen=True)
class IngestAbort:
    reason: str


IngestResult = Union[IngestOK, IngestAbort]


def ingest_v1(base: Path, text: str) -> IngestResult:
    """
    V3 ?꾩슜 ingest:
    - ?낅젰 text????ν븯吏 ?딅뒗???댁떆留??ъ슜)
    - slots.log(JSONL)?먮뒗 slot->offset留?湲곕줉 (phase2 SlotsLogReplay? ?명솚)
    - zbin?먮뒗 payload(理쒖냼) 湲곕줉
    """
    base = Path(base)
    paths = Goal1Paths(base)

    # ?낅젰 ?띿뒪??以꾨컮轅?湲덉?(濡쒓렇/?꾨젅?대컢 ?덉쟾)
    if "\n" in text or "\r" in text:
        return IngestAbort("newline in input text is not allowed")

    # slot id 寃곗젙: slots.log replay 寃곌낵??湲몄씠 + 1
    idx = SlotsLogReplay(paths.slots_path).replay()
    slot = len(idx.slot_to_offset) + 1

    # ExportV5 ?쒕え?묅앹? 留뚮뱾??寃곗젙濡?, V3 ?뚯뒪?몄뿉?쒕뒗 ???寃利???곸씠 ?꾨떂
    export = {
        "edges": [],
        "meta": {
            "search_depth": 0,
            "shard_origin": "goal1_v3",
            "timestamp": 0,
        },
        "nodes": [],
    }
    export_hash = _sha256_hex(_det_json(export))
    in_hash = _sha256_hex(text.encode("utf-8"))

    zbin = ZBinStore(paths.zbin_path)
    obj = {
        "slot": slot,
        "export_hash": export_hash,
        "in_hash": in_hash,
    }
    off = zbin.append_obj(obj)

    # slots.log append (JSONL) ??Phase2 SlotsLogReplay ?щ㎎ 以??
    rec = {"t": "PUT", "slot": slot, "off": off}
    _safe_append_line(paths.slots_path, json.dumps(rec, sort_keys=True, separators=(",", ":")))

    return IngestOK(slot=slot, off=off, export_hash=export_hash)

