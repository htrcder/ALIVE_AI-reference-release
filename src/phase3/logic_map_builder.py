from dataclasses import dataclass
from typing import List, Tuple

from phase2.split_rules import SplitRuleIndex


@dataclass(frozen=True)
class Edge:
    x: int
    y: int
    shard_id: int
    relation: str  # ?? "ROUTED_TO"


@dataclass(frozen=True)
class NodeMeta:
    x: int
    y: int
    a: int
    t_bake: int
    layer: int


@dataclass(frozen=True)
class LogicMap:
    nodes: Tuple[Tuple[int, int], ...]
    edges: Tuple[Edge, ...]
    adjacency: Tuple[Tuple[int, int, int], ...]
    node_meta: Tuple[NodeMeta, ...] = ()


class LogicMapBuilder:
    @staticmethod
    def build_edges(idx: SplitRuleIndex) -> List[Edge]:
        edges: List[Edge] = []
        for (x, y), shard in sorted(idx.route.items()):
            edges.append(
                Edge(
                    x=x,
                    y=y,
                    shard_id=shard,
                    relation="ROUTED_TO",
                )
            )
        return edges

    @staticmethod
    def build_logic_map(idx: SplitRuleIndex) -> LogicMap:
        edges = LogicMapBuilder.build_edges(idx)

        nodes = tuple(sorted((e.x, e.y) for e in edges))
        edges_tuple = tuple(edges)
        adjacency = tuple(sorted((e.x, e.y, e.shard_id) for e in edges))

        return LogicMap(
            nodes=nodes,
            edges=edges_tuple,
            adjacency=adjacency,
            node_meta=(),
        )
