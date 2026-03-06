# src/phase2/shard_engine.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

from phase2.depth_trigger import ChainDepthIndex, ShardSplitRequired, append_node
from phase2.lane import MAX_LANES
from phase2.png_tile import Tile
from phase2.split_rules import SplitRulesLog, SplitRuleIndex


@dataclass
class Shard:
    shard_id: int
    lanes: list[Tile]                 # 16 lanes
    depths: ChainDepthIndex           # (lane,x,y)->depth

    @classmethod
    def create(cls, shard_id: int, width: int, height: int) -> "Shard":
        lanes = [Tile.create(width, height) for _ in range(MAX_LANES)]
        return cls(shard_id=shard_id, lanes=lanes, depths=ChainDepthIndex())


class ShardEngine:
    """
    Phase2 Week3:
    - split_rules.log(SSOT) 湲곕컲?쇰줈 (x,y)->shard ?쇱슦??
    - ShardSplitRequired 諛쒖깮 ??split_rules.log??湲곕줉?섍퀬 shard+1濡??쇱슦???꾪솚
    """
    def __init__(self, *, split_log_path: Path, width: int, height: int):
        self.split_log = SplitRulesLog(split_log_path)
        self.rules: SplitRuleIndex = self.split_log.replay()
        self.width = width
        self.height = height
        self.shards: Dict[int, Shard] = {0: Shard.create(0, width, height)}

    def _ensure_shard(self, shard_id: int) -> Shard:
        if shard_id not in self.shards:
            self.shards[shard_id] = Shard.create(shard_id, self.width, self.height)
        return self.shards[shard_id]

    def route(self, x: int, y: int) -> int:
        return self.rules.get_shard(x, y)

    def put(self, x: int, y: int, head_slot_id: int) -> Tuple[int, int]:
        """
        諛섑솚: (shard_id, lane_id)
        """
        shard_id = self.route(x, y)
        shard = self._ensure_shard(shard_id)

        try:
            lane_id = append_node(shard.lanes, shard.depths, x, y, head_slot_id)
            return shard_id, lane_id
        except ShardSplitRequired:
            # split 諛쒖깮: ?대떦 (x,y)瑜?shard_id+1濡??쇱슦???꾪솚(理쒖냼 split 洹쒖튃)
            new_shard_id = shard_id + 1
            self.split_log.append_split(x, y, new_shard_id)

            # rules ?ъ쟻??SSOT replay)
            self.rules = self.split_log.replay()

            # ??shard 以鍮???put ?ъ떆??
            new_shard = self._ensure_shard(new_shard_id)
            lane_id = append_node(new_shard.lanes, new_shard.depths, x, y, head_slot_id)
            return new_shard_id, lane_id
