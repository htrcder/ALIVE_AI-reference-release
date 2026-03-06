# src/phase2/png_index.py
from __future__ import annotations

import struct


EMPTY_PIXEL = 0  # 0 = empty slot


def encode_pixel(head_slot_id: int) -> bytes:
    """
    Pixel = uint32 little-endian
    """
    if head_slot_id < 0 or head_slot_id > 0xFFFFFFFF:
        raise ValueError("head_slot_id out of range")
    return struct.pack("<I", head_slot_id)


def decode_pixel(data: bytes) -> int:
    if len(data) != 4:
        raise ValueError("pixel must be 4 bytes")
    return struct.unpack("<I", data)[0]
