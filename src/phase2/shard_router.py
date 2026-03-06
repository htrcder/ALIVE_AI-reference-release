# src/phase2/shard_router.py
from __future__ import annotations

from dataclasses import dataclass

from phase2.split_rules import SplitRuleIndex


@dataclass
class ShardRouter:
    """
    logical (x,y) -> shard_id
    split_rules.log媛 SSOT
    """

    rules: SplitRuleIndex

    def route(self, x: int, y: int) -> int:
        return self.rules.get_shard(x, y)
