# src/phase2/lane.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from phase2.png_tile import Tile
from phase2.png_index import EMPTY_PIXEL


MAX_LANES = 16  # lane_id: 0..15


class LaneExhausted(Exception):
    pass


def find_free_lane(tiles_by_lane: List[Tile], x: int, y: int) -> int:
    """
    Lane Expansion rule:
    - ?숈씪 (x,y)?먯꽌 異⑸룎?섎㈃ lane??0..15源뚯? ?쒖감 ?먯깋
    - 鍮꾩뼱?덈뒗 lane??泥?踰덉㎏瑜??좏깮(寃곗젙濡?
    - ?꾨? 李⑥엳?쇰㈃ LaneExhausted
    """
    if len(tiles_by_lane) != MAX_LANES:
        raise ValueError(f"tiles_by_lane must have {MAX_LANES} lanes")

    for lane_id in range(MAX_LANES):
        if tiles_by_lane[lane_id].get(x, y) == EMPTY_PIXEL:
            return lane_id
    raise LaneExhausted(f"No free lane for ({x},{y}) within 0..{MAX_LANES-1}")


def put_with_lane(tiles_by_lane: List[Tile], x: int, y: int, head_slot_id: int) -> int:
    """
    (x,y) ?쇰━ 醫뚰몴??洹몃?濡??좎??섍퀬, ?꾩슂??寃쎌슦 lane留??뺤옣?섏뿬 ???
    諛섑솚: ?ъ슜??lane_id
    """
    lane_id = find_free_lane(tiles_by_lane, x, y)
    tiles_by_lane[lane_id].set(x, y, head_slot_id)
    return lane_id
