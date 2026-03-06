from __future__ import annotations

import json
import zlib
from typing import Any, Dict, Iterator, Tuple


_FRAME_LEN_BYTES = 4
_FRAME_CRC_BYTES = 4
_FRAME_HDR_BYTES = _FRAME_LEN_BYTES + _FRAME_CRC_BYTES


def _u32le(n: int) -> bytes:
    return int(n).to_bytes(4, "little", signed=False)


def _read_u32le(b: bytes) -> int:
    return int.from_bytes(b, "little", signed=False)


def _crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def _deterministic_json_bytes(obj: Dict[str, Any]) -> bytes:
    # 결정론: key sort + compact separators
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return s.encode("utf-8")


def pack_frame(obj: Dict[str, Any]) -> bytes:
    payload = _deterministic_json_bytes(obj)
    crc = _crc32(payload)
    return _u32le(len(payload)) + _u32le(crc) + payload


def iter_frames(data: bytes) -> Iterator[Tuple[int, Dict[str, Any]]]:
    """
    data(bytes)에서 프레임을 순회한다.
    - partial tail(마지막 프레임이 덜 써진 상태)은 무시
    - CRC mismatch는 ValueError
    Yields: (offset, obj)
    """
    off = 0
    n = len(data)
    while True:
        if off + _FRAME_HDR_BYTES > n:
            return  # partial tail
        ln = _read_u32le(data[off : off + 4])
        crc = _read_u32le(data[off + 4 : off + 8])

        end = off + _FRAME_HDR_BYTES + ln
        if end > n:
            return  # partial tail

        payload = data[off + _FRAME_HDR_BYTES : end]
        if _crc32(payload) != crc:
            raise ValueError("zbin crc mismatch")

        obj = json.loads(payload.decode("utf-8"))
        yield off, obj

        off = end
