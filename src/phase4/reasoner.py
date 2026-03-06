from __future__ import annotations

import heapq
from typing import Optional, List, Tuple, Dict, Set, Iterable
from src.phase4.qc import QCEngine, QCResult


from src.phase3.logic_map_builder import LogicMap, NodeMeta
from src.phase4.intersection_engine import IntersectionEngine
from src.phase4.cost_engine import CostEngine
from src.phase4.layer_resolver import LayerResolver, Candidate


class ConflictError(RuntimeError):
    pass


class Reasoner:
    def __init__(self, logic_map: LogicMap):
        self.logic_map = logic_map

        self._index: Dict[Tuple[int, int], int] = {
            (x, y): shard
            for (x, y, shard) in self.logic_map.adjacency
        }

        self._virtual_edges = IntersectionEngine.build_virtual_edges(self.logic_map)

        vmap: Dict[Tuple[int, int], Set[Tuple[int, int]]] = {}
        for ve in self._virtual_edges:
            vmap.setdefault(ve.source, set()).add(ve.target)
            vmap.setdefault(ve.target, set()).add(ve.source)
        self._v_neighbors = vmap

        # node_meta -> dict for O(1) lookup (결정론: node_meta 튜플을 그대로 해시맵화)
        meta: Dict[Tuple[int, int], NodeMeta] = {}
        for nm in self.logic_map.node_meta:
            meta[(nm.x, nm.y)] = nm
        self._node_meta = meta
        self._winner_cache = None


    # -------------------------
    # Phase4 Week1~2 existing
    # -------------------------

    def resolve_shard(self, x: int, y: int) -> Optional[int]:
        return self._index.get((x, y))

    def resolve_by_relation(self, x: int, y: int, relation: str) -> Optional[int]:
        for edge in self.logic_map.edges:
            if edge.x == x and edge.y == y and edge.relation == relation:
                return edge.shard_id
        return None

    def find_nodes_by_shard(self, shard_id: int) -> List[Tuple[int, int]]:
        result: List[Tuple[int, int]] = []
        for edge in self.logic_map.edges:
            if edge.shard_id == shard_id:
                result.append((edge.x, edge.y))
        return sorted(result)

    def expand_connected_nodes(self, x: int, y: int) -> List[Tuple[int, int]]:
        shard = self.resolve_shard(x, y)
        if shard is None:
            return []
        return self.find_nodes_by_shard(shard)

    def neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        base = self.expand_connected_nodes(x, y)
        virt = list(self._v_neighbors.get((x, y), set()))
        merged = set(base) | set(virt)
        return sorted(merged)

    def _edge_for_node(self, x: int, y: int) -> Optional[object]:
        matches = [e for e in self.logic_map.edges if e.x == x and e.y == y]
        if not matches:
            return None
        matches.sort(key=lambda e: (e.relation, e.shard_id))
        return matches[0]

    # -------------------------
    # Phase4 Week3: Cost-aware 탐색
    # -------------------------

    def path_exists(self, sx: int, sy: int, tx: int, ty: int, question: str = "", winners_only: bool = False) -> bool:
        if (sx, sy) == (tx, ty):
            return True

        intent = CostEngine.extract_intent(question)
        if winners_only:
            if self._winner_cache is None:
                self.resolve_conflicts(t_now=10**9)
            allowed = self._winner_cache

        else:
            allowed = None

        heap: List[Tuple[float, int, int, int]] = [(0.0, 0, sx, sy)]
        best_cost: Dict[Tuple[int, int], float] = {(sx, sy): 0.0}
        visited: Set[Tuple[int, int]] = set()

        while heap:
            total_cost, path_len, x, y = heapq.heappop(heap)

            if (x, y) in visited:
                continue
            visited.add((x, y))

            if (x, y) == (tx, ty):
                return True

            for nx, ny in self.neighbors(x, y):
                if allowed is not None and (nx, ny) not in allowed:
                  continue

                if (nx, ny) in visited:
                    continue

                e = self._edge_for_node(nx, ny)
                if e is None:
                    class _Tmp:
                        x: int = nx
                        y: int = ny
                        shard_id: int = -1
                        relation: str = "DEFAULT"
                    step = CostEngine.cost(_Tmp(), intent)
                else:
                    step = CostEngine.cost(e, intent)

                nc = total_cost + step
                prev = best_cost.get((nx, ny))
                if prev is None or nc < prev - 1e-12:
                    best_cost[(nx, ny)] = nc
                    heapq.heappush(heap, (nc, path_len + 1, nx, ny))

        return False

    # -------------------------
    # Phase4 Week3: 판결 경로 연결 + Conflict 판결 강화
    # -------------------------

    def _group_conflicts(self) -> Dict[Tuple[int, int, str], List[object]]:
        groups: Dict[Tuple[int, int, str], List[object]] = {}
        for e in self.logic_map.edges:
            k = (e.x, e.y, e.relation)
            groups.setdefault(k, []).append(e)

        # 결정론: 그룹 내 정렬 고정
        for k, lst in groups.items():
            lst.sort(key=lambda ee: (ee.shard_id, ee.x, ee.y, ee.relation))
        return groups

    def _require_node_meta(self, x: int, y: int) -> NodeMeta:
        nm = self._node_meta.get((x, y))
        if nm is None:
            raise RuntimeError("metadata missing for conflict resolution")
        return nm

    def pick_best_evidence(
        self,
        edges: Iterable[object],
        *,
        t_now: int,
    ) -> Optional[object]:
        """동일 subject에 대한 다중 evidence 중 1개만 선택.
        - 메타는 반드시 LogicMap.node_meta에서만 읽는다.
        - 없으면 FAIL (Week3 Gate)
        """
        es = list(edges)
        if not es:
            return None

        # 결정론 후보 정렬
        es.sort(key=lambda ee: (ee.x, ee.y, ee.relation, ee.shard_id))

        cands: List[Candidate] = []
        for ee in es:
            nm = self._require_node_meta(ee.x, ee.y)

            key = f"{ee.x}:{ee.y}:{ee.relation}:{ee.shard_id}"
            cands.append(Candidate(layer=int(nm.layer), a=int(nm.a), t_bake=int(nm.t_bake), key=key))

        winner = LayerResolver.resolve(cands, t_now=t_now)
        if winner is None:
            return None

        win_key = winner.key
        for ee in es:
            k = f"{ee.x}:{ee.y}:{ee.relation}:{ee.shard_id}"
            if k == win_key:
                return ee
        return es[0]

    def resolve_conflicts(self, *, t_now: int) -> List[object]:
        """충돌을 '승자만 채택'으로 해결한 edge 목록 반환(패자 혼입 금지)."""
        groups = self._group_conflicts()
        winners: List[object] = []

        for k in sorted(groups.keys()):
            lst = groups[k]
            if len(lst) == 1:
                winners.append(lst[0])
                continue
            w = self.pick_best_evidence(lst, t_now=t_now)
            if w is not None:
                winners.append(w)

        winners.sort(key=lambda ee: (ee.x, ee.y, ee.relation, ee.shard_id))
        self._winner_cache = frozenset(
        (e.x, e.y) for e in winners
        )
        return winners

    def assert_no_conflicts(self) -> None:
        # 기존 의미 유지(호환): 충돌이 존재하면 에러
        seen: Dict[Tuple[int, int, str], int] = {}
        for e in self.logic_map.edges:
            key = (e.x, e.y, e.relation)
            prev = seen.get(key)
            if prev is None:
                seen[key] = e.shard_id
            else:
                if prev != e.shard_id:
                    raise ConflictError("logic_map conflict")

    def qc_connectivity(
        self,
        start: Tuple[int, int],
        target: Tuple[int, int],
        *,
        question: str = "",
        winners_only: bool = False,
        g_threshold: float = 0.0,
        max_steps: int = 800,
    ) -> QCResult:
        return QCEngine.connectivity_check(
            reasoner=self,
            start=start,
            target=target,
            question=question,
            winners_only=winners_only,
            g_threshold=g_threshold,
            max_steps=max_steps,
        )
    
    def respond_with_qc(self, start, target, *, question: str = "", winners_only: bool = False, retries: int = 2):

        from src.phase4.response_engine import ResponseEngine

        last = None
        for _ in range(retries + 1):
            qc = self.qc_connectivity(
                start,
                target,
                question=question,
                winners_only=winners_only,
            )
            last = ResponseEngine.from_qc(qc)
            if last.status == "OK":
                return last

        # exhausted
        return type(last)(
            status=last.status,
            detail=f"{last.detail}:exhausted"
        )

