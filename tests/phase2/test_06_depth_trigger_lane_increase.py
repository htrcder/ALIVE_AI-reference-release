# src/phase2/depth_trigger.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from src.phase2.png_tile import Tile
from src.phase2.png_index import EMPTY_PIXEL
from src.phase2.lane import MAX_LANES


DEPTH_LIMIT = 50  # Z-Chain 길이 상한


class ShardSplitRequired(Exception):
    pass


@dataclass
class ChainDepthIndex:
    """
    (lane, x, y) -> depth
    Phase2 Week2: Depth Trigger/Shard Split 트리거 검증용 인덱스(메모리 모델).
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
    # 결정론: lane_id 오름차순으로 첫 capacity lane 선택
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
    Append 규칙(Week2 2-2):
    - 기존 체인 중 depth<50인 lane이 있으면 그 lane에 append(헤드 갱신 + depth++)
    - 없고 빈 lane이 있으면 그 lane에 새 체인 시작(depth=1)
    - 빈 lane도 없으면 ShardSplitRequired
    반환: 사용된 lane_id
    """
    if len(tiles_by_lane) != MAX_LANES:
        raise ValueError(f"tiles_by_lane must have {MAX_LANES} lanes")

    lane = _find_lane_with_capacity(tiles_by_lane, depths, x, y)
    if lane is not None:
        # 기존 체인에 append: 헤드만 바뀜(픽셀 overwrite), depth++
        tiles_by_lane[lane].set(x, y, new_head_slot_id)
        depths.set(lane, x, y, depths.get(lane, x, y) + 1)
        return lane

    # depth<50인 체인이 없다면 빈 lane으로 새 체인 시작
    empty_lane = _find_empty_lane(tiles_by_lane, x, y)
    if empty_lane is not None:
        tiles_by_lane[empty_lane].set(x, y, new_head_slot_id)
        depths.set(empty_lane, x, y, 1)
        return empty_lane

    # lane_id가 16이 필요해지는 순간 = shard split 트리거
    raise ShardSplitRequired(f"Depth exhausted and no free lane at ({x},{y})")


def max_lookup_bound(used_lanes: int) -> int:
    """
    Gate: 최대 조회 상한 16*50=800 유지
    """
    if used_lanes < 0:
        used_lanes = 0
    if used_lanes > MAX_LANES:
        used_lanes = MAX_LANES
    return used_lanes * DEPTH_LIMIT
