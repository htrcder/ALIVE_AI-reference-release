# tests/phase2/test_05_lane_cap_16.py
import pytest

from src.phase2.png_tile import Tile
from src.phase2.lane import put_with_lane, LaneExhausted, MAX_LANES


def make_lanes(w: int, h: int):
    return [Tile.create(w, h) for _ in range(MAX_LANES)]


def test_lane_cap_16_enforced():
    lanes = make_lanes(1, 1)
    x, y = 0, 0

    # lane0..lane15 모두 점유
    for lane_id in range(MAX_LANES):
        lanes[lane_id].set(x, y, 1000 + lane_id)

    # 같은 (x,y)에 추가 저장 시도 -> 반드시 실패
    with pytest.raises(LaneExhausted):
        put_with_lane(lanes, x, y, 9999)
