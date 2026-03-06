# src/knowledge_log.py
from __future__ import annotations

import json
import os
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, Optional

from src.phase2.safe_write import atomic_write_bytes


# -----------------------------------------------------------------------------
# KnowledgeLog (non-SSOT ingest index)
# - Append-only
# - Safe-Write Protocol via atomic_write_bytes:
#     Write(temp) -> fsync(temp) -> rename/replace(final) -> dir_fsync(parent)
# - Record framing:
#     [len: u32 little][crc32: u32 little][payload: bytes]
#   payload is deterministic JSON bytes (sorted keys, compact separators)
# - partial tail recovery:
#     ignore incomplete last frame
# -----------------------------------------------------------------------------

_FRAME_LEN_BYTES = 4
_FRAME_CRC_BYTES = 4
_FRAME_HDR_BYTES = _FRAME_LEN_BYTES + _FRAME_CRC_BYTES

# 정책: 원문/HTML/snippet/자연어 텍스트 저장 금지 (값(value)도 금지)
# => 여기서는 "field name" 기준 최소 방어만 한다.
_BANNED_VALUE_KEYS = {
    "raw",
    "snippet",
    "html",
    "text",
    "content",
    "body",
    "question",
    "evidence",
}


def _u32le(n: int) -> bytes:
    return int(n).to_bytes(4, "little", signed=False)


def _read_u32le(b: bytes) -> int:
    return int.from_bytes(b, "little", signed=False)


def _deterministic_json_bytes(obj: Dict[str, Any]) -> bytes:
    # 결정론: sort_keys + separators
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return s.encode("utf-8")


def _crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def _validate_record_shape(rec: Dict[str, Any]) -> None:
    # 1) banned key 방어 (record 내부 key 기준)
    for k in rec.keys():
        lk = str(k).lower()
        if lk in _BANNED_VALUE_KEYS:
            raise ValueError(f"banned key in knowledge record: {k}")

    # 2) 최소 필드 체크 (필수는 slot_id / kind / ts)
    #    - 원문 텍스트 대신 slot_id/해시/타입 같은 "재구축 가능한 참조"만 허용하는 의도
    for req in ("slot_id", "kind", "ts"):
        if req not in rec:
            raise ValueError(f"missing required field: {req}")

    # 3) tombstone / null 구분 (동시에 true 금지)
    tomb = bool(rec.get("tombstone", False))
    nul = bool(rec.get("is_null", False))
    if tomb and nul:
        raise ValueError("tombstone and is_null cannot both be true")


@dataclass(frozen=True)
class KnowledgeRecord:
    slot_id: str
    kind: str
    ts: int
    shard: Optional[int] = None
    tombstone: bool = False
    is_null: bool = False
    # 추가 메타(재구축 가능): hash/type/tag 등만
    meta: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "slot_id": self.slot_id,
            "kind": self.kind,
            "ts": int(self.ts),
            "tombstone": bool(self.tombstone),
            "is_null": bool(self.is_null),
        }
        if self.shard is not None:
            d["shard"] = int(self.shard)
        if self.meta:
            # meta도 원문 금지. 키만 최소 방어(값까지 검사하진 않음)
            for k in self.meta.keys():
                lk = str(k).lower()
                if lk in _BANNED_VALUE_KEYS:
                    raise ValueError(f"banned key in meta: {k}")
            d["meta"] = self.meta
        _validate_record_shape(d)
        return d


class KnowledgeLog:
    """
    Non-SSOT ingest index log.

    - File path default: <base_dir>/knowledge.log
    - This log MUST be rebuildable from (zbin + slots.log replay).
    """

    def __init__(self, base_dir: Path | str = ".", filename: str = "knowledge.log"):
        self.base_dir = Path(base_dir)
        self.path = self.base_dir / filename

    # -----------------------------
    # Public API
    # -----------------------------
    def append(self, record: Dict[str, Any] | KnowledgeRecord) -> None:
        """
        Append one record (append-only).
        Uses safe-write atomic replace of whole file:
          read existing bytes -> append frame -> atomic_write_bytes(final, new_bytes)

        NOTE: This is not performance-optimized. It's correctness-first.
        """
        if isinstance(record, KnowledgeRecord):
            rec_dict = record.to_dict()
        else:
            if not isinstance(record, dict):
                raise TypeError("record must be dict or KnowledgeRecord")
            _validate_record_shape(record)
            rec_dict = record

        payload = _deterministic_json_bytes(rec_dict)
        crc = _crc32(payload)
        frame = _u32le(len(payload)) + _u32le(crc) + payload

        old = b""
        if self.path.exists():
            old = self.path.read_bytes()

        new_bytes = old + frame
        atomic_write_bytes(self.path, new_bytes)

    def iter_records(self) -> Iterator[Dict[str, Any]]:
        """
        Iterate records, ignoring partial tail.
        CRC mismatch raises ValueError (caller may decide to discard & rebuild).
        """
        if not self.path.exists():
            return iter(())

        data = self.path.read_bytes()
        return self._iter_from_bytes(data)

    def verify_crc(self) -> None:
        """
        Full scan. If CRC mismatch occurs -> raise ValueError.
        partial tail is ignored (not an error).
        """
        if not self.path.exists():
            return
        data = self.path.read_bytes()
        for _ in self._iter_from_bytes(data):
            pass

    def discard(self) -> None:
        """
        Since this is non-SSOT, it's allowed to discard.
        (Used when mismatch/corruption is detected, followed by rebuild.)
        """
        try:
            if self.path.exists():
                os.remove(self.path)
        except FileNotFoundError:
            return

    def rebuild_from_ssot(self, *_args: Any, **_kwargs: Any) -> None:
        """
        Placeholder: must rebuild from (zbin + slots.log replay).
        This will be wired in later steps.

        Keeping as explicit stub to prevent silent behavior change.
        """
        raise NotImplementedError("rebuild_from_ssot must be implemented/wired in later steps")

    # -----------------------------
    # Internal parsing
    # -----------------------------
    @staticmethod
    def _iter_from_bytes(data: bytes) -> Iterator[Dict[str, Any]]:
        n = len(data)
        i = 0
        while True:
            if i + _FRAME_HDR_BYTES > n:
                # no more full header => partial tail ignored
                return

            length = _read_u32le(data[i : i + _FRAME_LEN_BYTES])
            crc = _read_u32le(data[i + _FRAME_LEN_BYTES : i + _FRAME_HDR_BYTES])
            i += _FRAME_HDR_BYTES

            if length < 0:
                raise ValueError("negative frame length (corrupt)")

            if i + length > n:
                # partial tail => ignore
                return

            payload = data[i : i + length]
            i += length

            if _crc32(payload) != crc:
                raise ValueError("CRC mismatch in knowledge.log")

            obj = json.loads(payload.decode("utf-8"))
            if not isinstance(obj, dict):
                raise ValueError("invalid record payload (not dict)")
            _validate_record_shape(obj)
            yield obj
