# src/phase2/png_tile.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from phase2.png_index import encode_pixel, decode_pixel, EMPTY_PIXEL


@dataclass
class Tile:
    """
    PNG 1?μ쓣 諛붾줈 ?곗? ?딄퀬,
    ?숈씪??遺덈? 洹쒖튃??媛吏?'硫붾え由????踰꾪띁'濡?癒쇱? 寃利앺븳??
    (Phase2 Week1: endianness/醫뚰몴 遺덈?/?몃뜳??怨꾩링 遺꾨━)
    """
    width: int
    height: int
    buf: bytearray

    @classmethod
    def create(cls, width: int, height: int) -> "Tile":
        if width <= 0 or height <= 0:
            raise ValueError("invalid tile size")
        # 1 pixel = 4 bytes
        return cls(width, height, bytearray(width * height * 4))

    def _idx(self, x: int, y: int) -> int:
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            raise IndexError("out of bounds")
        return (y * self.width + x) * 4

    def get(self, x: int, y: int) -> int:
        i = self._idx(x, y)
        return decode_pixel(bytes(self.buf[i:i+4]))

    def set(self, x: int, y: int, head_slot_id: int) -> None:
        i = self._idx(x, y)
        self.buf[i:i+4] = encode_pixel(head_slot_id)

    def is_empty(self, x: int, y: int) -> bool:
        return self.get(x, y) == EMPTY_PIXEL
