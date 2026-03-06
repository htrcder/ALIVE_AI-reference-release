# tests/phase2/test_07_shard_split_trigger.py
import pytest
from src.phase2.png_tile import Tile
from src.phase2.lane import MAX_LANES
from src.phase2.depth_trigger import ChainDepthIndex, append_node, DEPTH_LIMIT, ShardSplitRequired, max_lookup_bound

def make_lanes(w: int, h: int):
    return [Tile.create(w, h) for _ in range(MAX_LANES)]

def test_shard_split_required_when_all_lanes_depth_full():
    lanes = make_lanes(1, 1)
    depths = ChainDepthIndex()
    x, y = 0, 0

    # 16 lanes * depth 50 = 800번 append로 정확히 꽉 채움
    for i in range(MAX_LANES * DEPTH_LIMIT):
        append_node(lanes, depths, x, y, new_head_slot_id=100000 + i)

    # sanity: 모든 lane이 비어있지 않고, depth=50이어야 함
    for lane in range(MAX_LANES):
        assert lanes[lane].get(x, y) != 0
        assert depths.get(lane, x, y) == DEPTH_LIMIT

    # 801번째에서 split 트리거
    with pytest.raises(ShardSplitRequired):
        append_node(lanes, depths, x, y, new_head_slot_id=777777)

