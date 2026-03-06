# src/phase2/depth_trigger.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from phase2.png_tile import Tile
from phase2.png_index import EMPTY_PIXEL
from phase2.lane import MAX_LANES


DEPTH_LIMIT = 50  # Z-Chain 湲몄씠 ?곹븳


class ShardSplitRequired(Exception):
    pass


@dataclass
class ChainDepthIndex:
    """
    (lane, x, y) -> depth
    Phase2 Week2: Depth Trigger/Shard Split ?몃━嫄?寃利앹슜 ?몃뜳??硫붾え由?紐⑤뜽).
    """
    depth: Dict[Tuple[int, int, int], int] = field(default_factory=dict)

    def get(self, lane: int, x: int, y: int) -> int:
        return self.depth.get((lane, x, y), 0)

    def set(self, lane: int, x: int, y: int, d: int) -> None:
        self.depth[(lane, x, y)] = d


def _find_lane_with_capacity(
    tiles_by_lane: List[Tile],
    depths: ChainDepthIndex,
    x: int,
    y: int,
) -> int | None:
    # 寃곗젙濡? lane_id ?ㅻ쫫李⑥닚?쇰줈 泥?capacity lane ?좏깮
    for lane in range(MAX_LANES):
        head = tiles_by_lane[lane].get(x, y)
        if head == EMPTY_PIXEL:
            continue
        if depths.get(lane, x, y) < DEPTH_LIMIT:
            return lane
    return None


def _find_empty_lane(
    tiles_by_lane: List[Tile],
    x: int,
    y: int,
) -> int | None:
    for lane in range(MAX_LANES):
        if tiles_by_lane[lane].get(x, y) == EMPTY_PIXEL:
            return lane
    return None


def append_node(
    tiles_by_lane: List[Tile],
    depths: ChainDepthIndex,
    x: int,
    y: int,
    new_head_slot_id: int,
) -> int:
    """
    Append 洹쒖튃(Week2 2-2):
    - 湲곗〈 泥댁씤 以?depth<50??lane???덉쑝硫?洹?lane??append(?ㅻ뱶 媛깆떊 + depth++)
    - ?녾퀬 鍮?lane???덉쑝硫?洹?lane????泥댁씤 ?쒖옉(depth=1)
    - 鍮?lane???놁쑝硫?ShardSplitRequired
    諛섑솚: ?ъ슜??lane_id
    """
    if len(tiles_by_lane) != MAX_LANES:
        raise ValueError(f"tiles_by_lane must have {MAX_LANES} lanes")

    lane = _find_lane_with_capacity(tiles_by_lane, depths, x, y)
    if lane is not None:
        # 湲곗〈 泥댁씤??append: ?ㅻ뱶留?諛붾??쎌? overwrite), depth++
        tiles_by_lane[lane].set(x, y, new_head_slot_id)
        depths.set(lane, x, y, depths.get(lane, x, y) + 1)
        return lane

    # depth<50??泥댁씤???녿떎硫?鍮?lane?쇰줈 ??泥댁씤 ?쒖옉
    empty_lane = _find_empty_lane(tiles_by_lane, x, y)
    if empty_lane is not None:
        tiles_by_lane[empty_lane].set(x, y, new_head_slot_id)
        depths.set(empty_lane, x, y, 1)
        return empty_lane

    # lane_id媛 16???꾩슂?댁????쒓컙 = shard split ?몃━嫄?
    raise ShardSplitRequired(f"Depth exhausted and no free lane at ({x},{y})")


def max_lookup_bound(used_lanes: int) -> int:
    """
    Gate: 理쒕? 議고쉶 ?곹븳 16*50=800 ?좎?
    """
    if used_lanes < 0:
        used_lanes = 0
    if used_lanes > MAX_LANES:
        used_lanes = MAX_LANES
    return used_lanes * DEPTH_LIMIT
