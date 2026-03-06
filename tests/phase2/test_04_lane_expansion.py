# tests/phase2/test_04_lane_expansion.py
from src.phase2.png_tile import Tile
from src.phase2.lane import put_with_lane, MAX_LANES
from src.phase2.png_index import EMPTY_PIXEL


def make_lanes(w: int, h: int):
    return [Tile.create(w, h) for _ in range(MAX_LANES)]


def test_lane_expands_on_collision_logical_coord_stays():
    lanes = make_lanes(1, 1)
    x, y = 0, 0

    # lane0에 이미 값이 있음
    lanes[0].set(x, y, 111)
    assert lanes[0].get(x, y) == 111

    # 같은 (x,y)에 새 값 저장 -> lane1로 가야 함
    used = put_with_lane(lanes, x, y, 222)
    assert used == 1

    # 논리좌표(x,y)는 동일하며 lane만 달라짐
    assert lanes[0].get(x, y) == 111
    assert lanes[1].get(x, y) == 222

    # 다른 lane들은 여전히 empty
    for i in range(2, MAX_LANES):
        assert lanes[i].get(x, y) == EMPTY_PIXEL
