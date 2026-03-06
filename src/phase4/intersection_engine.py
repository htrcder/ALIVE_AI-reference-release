from dataclasses import dataclass
from typing import List, Tuple

from src.phase3.logic_map_builder import LogicMap


@dataclass(frozen=True)
class VirtualEdge:
    source: Tuple[int, int]
    target: Tuple[int, int]
    shard_id: int
    relation: str = "INTERSECTION"


class IntersectionEngine:
    """
    Phase4 Week2:
    Virtual intersection edges (in-memory only)
    """

    @staticmethod
    def build_virtual_edges(logic_map: LogicMap) -> List[VirtualEdge]:
        # shard_id -> nodes
        shard_groups = {}

        for e in logic_map.edges:
            shard_groups.setdefault(e.shard_id, []).append((e.x, e.y))

        virtual_edges = []

        for shard_id, nodes in shard_groups.items():
            if len(nodes) < 2:
                continue

            nodes_sorted = sorted(nodes)

            # 모든 쌍 생성 (결정론)
            for i in range(len(nodes_sorted)):
                for j in range(i + 1, len(nodes_sorted)):
                    virtual_edges.append(
                        VirtualEdge(
                            source=nodes_sorted[i],
                            target=nodes_sorted[j],
                            shard_id=shard_id,
                        )
                    )

        return virtual_edges
