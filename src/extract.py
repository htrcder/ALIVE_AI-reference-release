from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple, Optional
import hashlib

from src.runtime.llm_client import validate_exportv5, AbortError
from src.phase3.logic_map_builder import LogicMap, Edge, NodeMeta
from src.phase4.reasoner import Reasoner, ConflictError


# -----------------------------
# Public result types
# -----------------------------

@dataclass(frozen=True)
class PromoteResult:
    status: str                 # "OK" | "UNKNOWN"
    detail: str
    exportv5: Dict[str, Any]    # winners_only 적용된 ExportV5 (UNKNOWN이면 원본/부분본 가능)


# -----------------------------
# Helpers: A-Channel clamp
# -----------------------------
def _clamp_trust(a: int) -> int:
    """
    A-Channel 8bit 중 상위 6bit(trust) 안전 규칙:
    - trust 0x00~0x03이면 0x04로 클램프
    - '전체 A를 0x00으로 덮어쓰지 않는다'는 Safe-Write/삭제정책 쪽에서 다루되,
      여기서는 "유효 trust 바닥"만 보장한다.
    """
    if 0 <= a <= 0x03:
        return 0x04
    return a & 0xFF


def _stable_hash_u64(s: str) -> int:
    # 결정론: 동일 입력 → 동일 출력
    h = hashlib.sha256(s.encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big")


# -----------------------------
# Step2: Deterministic Extract (minimal but valid)
# -----------------------------
def extract(utterance: str) -> Dict[str, Any]:
    # utterance 자체를 payload에 넣지 않고, 해시만 남김
    u = _stable_hash_u64(utterance)

    x = int(u % 97)
    y = int((u // 97) % 97)

    exportv5: Dict[str, Any] = {
        "meta": {
            "timestamp": int(u % (10**9)),
            "shard_origin": "extract",
            "search_depth": 0,
        },
        "nodes": [
            {
                "x": x,
                "y": y,
                "layer": 2,
                "a": 0x04,
                "t_bake": int(u % (10**9)),
            }
        ],
        "edges": [
            {
                "x": x,
                "y": y,
                "relation": "ROUTED_TO",
                "shard_id": 0,
            }
        ],
    }

    validate_exportv5(exportv5)
    return exportv5


# -----------------------------
# Step3: QC + Collision + winners_only
# -----------------------------
def promote_with_qc_and_winners_only(
    exportv5: Dict[str, Any],
    *,
    t_now: int,
    qc_start: Optional[Tuple[int, int]] = None,
    qc_target: Optional[Tuple[int, int]] = None,
    question: str = "",
) -> PromoteResult:
    """
    Extract → QC → (충돌 unresolved면 UNKNOWN) → winners_only 적용
    - 저장은 여기서 하지 않는다. (SSOT append는 Step4~에서)
    """
    # 1) 구조 검증(금지키/최상위키)
    validate_exportv5(exportv5)

    # 2) LogicMap 구성 (Reasoner는 LogicMap 기반)
    logic_map = _logic_map_from_exportv5(exportv5)

    # 3) winners_only(=conflict 판결) 준비
    r = Reasoner(logic_map)

    # 충돌이 "있는 상태" 자체는 허용되지만,
    # 판결(winner 선택)이 실패하거나(메타 누락/LayerResolver None 등) → UNKNOWN
    try:
        winners_edges = r.resolve_conflicts(t_now=t_now)
    except (RuntimeError, ConflictError) as e:
        return PromoteResult(status="UNKNOWN", detail=f"conflict_unresolved:{e}", exportv5=exportv5)

    # winners_only 적용: edge losers 제거
    winners_export = _apply_winners_only(exportv5, winners_edges)

    # 4) QC (체크리스트에서 “QC 통과만 저장”, “충돌 발생 시 UNKNOWN” 요구):contentReference[oaicite:5]{index=5}
    #    여기서는 Phase4 QCEngine(connectivity)로 최소 적용.
    if qc_start is not None and qc_target is not None:
        qc = r.qc_connectivity(
            qc_start,
            qc_target,
            question=question,
            winners_only=True,
        )
        if not qc.ok:
            return PromoteResult(status="UNKNOWN", detail=f"qc_fail:{qc.reason}", exportv5=winners_export)

    # 5) trust(A-Channel) 클램프 재보증
    winners_export = _clamp_export_trust(winners_export)

    return PromoteResult(status="OK", detail="ok", exportv5=winners_export)


# -----------------------------
# Internal: ExportV5 -> LogicMap
# -----------------------------
def _logic_map_from_exportv5(exportv5: Dict[str, Any]) -> LogicMap:
    nodes_raw = exportv5.get("nodes", [])
    edges_raw = exportv5.get("edges", [])

    metas: List[NodeMeta] = []
    nodes: List[Tuple[int, int]] = []

    for n in nodes_raw:
        x = int(n["x"])
        y = int(n["y"])
        a = _clamp_trust(int(n.get("a", 0x04)))
        t_bake = int(n.get("t_bake", 0))
        layer = int(n.get("layer", 2))
        metas.append(NodeMeta(x=x, y=y, a=a, t_bake=t_bake, layer=layer))
        nodes.append((x, y))

    edges: List[Edge] = []
    for e in edges_raw:
        edges.append(
            Edge(
                x=int(e["x"]),
                y=int(e["y"]),
                shard_id=int(e["shard_id"]),
                relation=str(e["relation"]),
            )
        )

    # adjacency는 Reasoner 기본 인덱스용 (x,y,shard)
    adjacency = tuple(sorted((ee.x, ee.y, ee.shard_id) for ee in edges))

    return LogicMap(
        nodes=tuple(sorted(set(nodes))),
        edges=tuple(sorted(edges, key=lambda ee: (ee.x, ee.y, ee.relation, ee.shard_id))),
        adjacency=adjacency,
        node_meta=tuple(sorted(metas, key=lambda m: (m.x, m.y, m.layer, m.a, m.t_bake))),
    )


def _apply_winners_only(exportv5: Dict[str, Any], winners_edges: List[object]) -> Dict[str, Any]:
    allowed = {(int(e.x), int(e.y), str(e.relation), int(e.shard_id)) for e in winners_edges}

    filtered_edges: List[Dict[str, Any]] = []
    for e in exportv5["edges"]:
        k = (int(e["x"]), int(e["y"]), str(e["relation"]), int(e["shard_id"]))
        if k in allowed:
            filtered_edges.append(e)

    # nodes는 일단 유지(나중에 edge 기반으로 정리해도 되는데 Step3 범위 밖)
    out = {
        "meta": dict(exportv5["meta"]),
        "nodes": list(exportv5["nodes"]),
        "edges": filtered_edges,
    }
    validate_exportv5(out)
    return out


def _clamp_export_trust(exportv5: Dict[str, Any]) -> Dict[str, Any]:
    nodes2: List[Dict[str, Any]] = []
    for n in exportv5["nodes"]:
        nn = dict(n)
        nn["a"] = _clamp_trust(int(nn.get("a", 0x04)))
        nodes2.append(nn)

    out = {"meta": dict(exportv5["meta"]), "nodes": nodes2, "edges": list(exportv5["edges"])}
    validate_exportv5(out)
    return out
