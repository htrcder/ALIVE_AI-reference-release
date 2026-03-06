# src/phase8/real_reasoner.py

from __future__ import annotations

import os
import re

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple, Any, List

from phase2.split_rules import SplitRulesLog
from src.phase3.logic_map_builder import LogicMapBuilder
from src.phase4.reasoner import Reasoner as Phase4Reasoner


_COORD_RE = re.compile(r"\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)")
_COORD_BRACKET_RE = re.compile(r"\[\s*(-?\d+)\s*,\s*(-?\d+)\s*\]")
_COORD_PAIR_RE = re.compile(r"(?<!\d)(-?\d+)\s*,\s*(-?\d+)(?!\d)")


@dataclass(frozen=True)
class RealReasonerConfig:
    split_rules_log: Path
    # (?뺤옣) knowledge.log??SSOT ?꾨떂. ?뚰듃 ?몃뜳???ш뎄異?媛??濡쒕쭔 ?ъ슜.
    knowledge_log: Optional[Path] = None


def _load_knowledge_hints(cfg: RealReasonerConfig) -> Any:
    """
    ?덉젙???곗꽑 洹쒖튃:
    - knowledge.log??SSOT媛 ?꾨땲誘濡? ?쎄린 ?ㅽ뙣/遺덉씪移?遺遺꾩넀?곸? '臾댁떆'媛 ?뺣떟.
    - ???⑥닔??諛섑솚媛믪? ?깅뒫 ?뚰듃濡쒕쭔 ?곕ŉ, 理쒖쥌 ?묐떟??寃곗젙??愿?ы븯硫?????
    """
    if cfg.knowledge_log is None:
        return None
    try:
        from src.knowledge_log import KnowledgeLog  # type: ignore
        return KnowledgeLog(cfg.knowledge_log).replay()
    except Exception:
        return None


def parse_two_coords(question: str) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
    """
    ?낅젰 洹쒓꺽(寃곗젙濡?:
    - question ?덉뿉 醫뚰몴 2媛쒓? 諛섎뱶???ы븿?섏뼱????
    - ?곗꽑?쒖쐞:
      1) (x,y)  2) [x,y]  3) x,y ??
    """
    m = _COORD_RE.findall(question)
    if len(m) >= 2:
        (x1, y1) = (int(m[0][0]), int(m[0][1]))
        (x2, y2) = (int(m[1][0]), int(m[1][1]))
        return (x1, y1), (x2, y2)

    b = _COORD_BRACKET_RE.findall(question)
    if len(b) >= 2:
        (x1, y1) = (int(b[0][0]), int(b[0][1]))
        (x2, y2) = (int(b[1][0]), int(b[1][1]))
        return (x1, y1), (x2, y2)

    p = _COORD_PAIR_RE.findall(question)
    if len(p) >= 2:
        (x1, y1) = (int(p[0][0]), int(p[0][1]))
        (x2, y2) = (int(p[1][0]), int(p[1][1]))
        return (x1, y1), (x2, y2)

    return None


def _ring_candidates(cx: int, cy: int, r: int) -> List[Tuple[int, int]]:
    """
    留⑦빐??嫄곕━ r??醫뚰몴???ㅼ씠?꾨が??留???寃곗젙濡좎쟻?쇰줈 ?앹꽦.
    ?뺣젹 洹쒖튃: (x, y) ?ㅻ쫫李⑥닚.
    """
    if r == 0:
        return [(cx, cy)]

    pts = []
    for dx in range(-r, r + 1):
        dy = r - abs(dx)
        pts.append((cx + dx, cy + dy))
        if dy != 0:
            pts.append((cx + dx, cy - dy))
    return sorted(set(pts))

def _nearest_routed_coord(
    *,
    idx,
    x: int,
    y: int,
    max_r: int,
) -> Optional[Tuple[int, int, int]]:
    """
    (x,y) 洹쇱쿂?먯꽌 shard != 0 ??醫뚰몴 1媛쒕? 寃곗젙濡좎쟻?쇰줈 ?좏깮.
    return: (nx, ny, shard_id)
    tie-break: (r, x, y)
    """
    for r in range(0, max_r + 1):
        for (nx, ny) in _ring_candidates(x, y, r):
            s = idx.get_shard(nx, ny)
            if s != 0:
                return (nx, ny, s)
    return None



def _nearest_coord_in_shard(
    *,
    idx,
    x: int,
    y: int,
    want_shard: int,
    max_r: int,
) -> Optional[Tuple[int, int]]:
    """
    (x,y) 洹쇱쿂?먯꽌 want_shard濡??쇱슦?낅릺??媛??媛源뚯슫 醫뚰몴 1媛쒕? 寃곗젙濡좎쟻?쇰줈 ?좏깮.
    tie-break: (留⑦빐??嫄곕━ r, x, y)
    """
    for r in range(0, max_r + 1):
        for (nx, ny) in _ring_candidates(x, y, r):
            if idx.get_shard(nx, ny) == want_shard:
                return (nx, ny)
    return None


def answer_with_phase4(question: str, *, cfg: RealReasonerConfig) -> str:
    """
    Phase8 Step6:
    - split_rules.log(SSOT) replay ??LogicMap ??Phase4Reasoner(QC) ?ㅽ뻾
    - ?ㅽ뙣/?낅젰 誘몄땐議깆? UNKNOWN
    (?뺤옣 Step4)
    - knowledge.log???뚰듃 ?몃뜳?ㅻ줈 '?쎌쓣 ?섎뒗' ?덉쑝?? 理쒖쥌 異쒕젰? SSOT(zbin+slots) 湲곗??쇰줈 ?숈씪?댁빞 ??
    """
    _ = _load_knowledge_hints(cfg)

    coords = parse_two_coords(question)
    if coords is None:
        return "UNKNOWN"

    start, target = coords

    idx = SplitRulesLog(cfg.split_rules_log).replay()
    logic_map = LogicMapBuilder.build_logic_map(idx)
    r = Phase4Reasoner(logic_map)

    ss = idx.get_shard(start[0], start[1])
    ts = idx.get_shard(target[0], target[1])

    def _unknown_with_meta(cause: str, extra: str = "") -> str:
        meta = (
            f"start=({start[0]},{start[1]});"
            f"target=({target[0]},{target[1]});"
            f"shard_s={ss};shard_t={ts};"
            f"cause={cause}"
        )
        if extra:
            meta += f";{extra}"
        return f"UNKNOWN:{meta}"

    # opt-in flags (default OFF to avoid silent behavior change)
    autofix_ds = os.getenv("ALIVE_AUTOFIX_DIFFERENT_SHARD", "0") == "1"
    autofix_no_route = os.getenv("ALIVE_AUTOFIX_NO_ROUTE", "0") == "1"

    # 0) ?뺤긽 耳?댁뒪(?숈씪 ?ㅻ뱶): 湲곗〈 ?숈옉 ?곗꽑
    if ss == ts and ss != 0:
        out = r.respond_with_qc(start, target, question=question, winners_only=True, retries=2)
        if out.status == "OK":
            explain = (
                f"OK because both coords are routed to the same shard "
                f"(shard={ss}) and QC verified the result."
            )
            meta = (
                f"start=({start[0]},{start[1]})"
                f";target=({target[0]},{target[1]})"
                f";shard_s={ss};shard_t={ts}"
                f";retries=2;winners_only=1"
                f";explain={explain}"
            )
            d = out.detail.strip() if isinstance(out.detail, str) else ""
            if d:
                return f"OK:verified:{meta};p4={d}"
            return f"OK:verified:{meta}"
        return _unknown_with_meta("QC_FAIL")

    # 1) DIFFERENT_SHARD
    #    - 湲곕낯媛?OFF): 湲곗〈 ?섎? ?좎?(UNKNOWN)
    #    - opt-in(ON): ?댁꽍 蹂댁젙(auto-fix)?쇰줈留??ъ떆??SSOT ?곌린/蹂寃??놁쓬)
    if ss != 0 and ts != 0 and ss != ts:
        if autofix_ds:
            # 怨좎젙 ?뚮씪誘명꽣(?깅뒫/寃곗젙濡?: 諛섍꼍 2源뚯?留??먯깋
            max_r = 2

            # 1-a) target 洹쇱쿂?먯꽌 start ?ㅻ뱶(ss)濡??쇱슦?낅릺??醫뚰몴瑜?李얠븘 ?ъ떆??
            t2 = _nearest_coord_in_shard(
                idx=idx, x=target[0], y=target[1], want_shard=ss, max_r=max_r
            )
            if t2 is not None:
                out = r.respond_with_qc(start, t2, question=question, winners_only=True, retries=2)
                if out.status == "OK":
                    explain = (
                        f"OK after cross-shard auto-fix: target adjusted within R={max_r} "
                        f"to match start shard (shard={ss})."
                    )
                    meta = (
                        f"start=({start[0]},{start[1]})"
                        f";target=({target[0]},{target[1]})"
                        f";target_fix=({t2[0]},{t2[1]})"
                        f";shard_s={ss};shard_t={ts}"
                        f";retries=2;winners_only=1"
                        f";explain={explain}"
                    )
                    d = out.detail.strip() if isinstance(out.detail, str) else ""
                    if d:
                        return f"OK:verified:{meta};p4={d}"
                    return f"OK:verified:{meta}"

            # 1-b) start 洹쇱쿂?먯꽌 target ?ㅻ뱶(ts)濡??쇱슦?낅릺??醫뚰몴瑜?李얠븘 ?ъ떆??
            s2 = _nearest_coord_in_shard(
                idx=idx, x=start[0], y=start[1], want_shard=ts, max_r=max_r
            )
            if s2 is not None:
                out = r.respond_with_qc(s2, target, question=question, winners_only=True, retries=2)
                if out.status == "OK":
                    explain = (
                        f"OK after cross-shard auto-fix: start adjusted within R={max_r} "
                        f"to match target shard (shard={ts})."
                    )
                    meta = (
                        f"start=({start[0]},{start[1]})"
                        f";start_fix=({s2[0]},{s2[1]})"
                        f";target=({target[0]},{target[1]})"
                        f";shard_s={ss};shard_t={ts}"
                        f";retries=2;winners_only=1"
                        f";explain={explain}"
                    )
                    d = out.detail.strip() if isinstance(out.detail, str) else ""
                    if d:
                        return f"OK:verified:{meta};p4={d}"
                    return f"OK:verified:{meta}"

            # auto-fix ?ㅽ뙣 ??UNKNOWN ?좎? (cause??洹몃?濡?DIFFERENT_SHARD)
            return _unknown_with_meta("DIFFERENT_SHARD", extra="autofix=fail")

        # ??湲곕낯媛?OFF: 臾댁“嫄?UNKNOWN ?좎? (silent change 諛⑹?)
        return _unknown_with_meta("DIFFERENT_SHARD")

    # 2) NO_ROUTE_* ?먮룞 蹂댁젙 (opt-in)
    max_r = 3  # ?깅뒫/寃곗젙濡?怨좎젙

    if autofix_no_route:
        # start 誘몃씪?고똿?대㈃: start 二쇰??먯꽌 routed 醫뚰몴 李얠븘??start_fix濡??ъ떆??
        if ss == 0 and ts != 0:
            s_fix = _nearest_routed_coord(idx=idx, x=start[0], y=start[1], max_r=max_r)
            if s_fix is not None:
                sx, sy, s_shard = s_fix
                out = r.respond_with_qc((sx, sy), target, question=question, winners_only=True, retries=2)
                if out.status == "OK":
                    explain = f"OK after NO_ROUTE_START auto-fix within R={max_r}."
                    meta = (
                        f"start=({start[0]},{start[1]})"
                        f";start_fix=({sx},{sy})"
                        f";target=({target[0]},{target[1]})"
                        f";shard_s=0;shard_fix={s_shard};shard_t={ts}"
                        f";retries=2;winners_only=1"
                        f";explain={explain}"
                    )
                    d = out.detail.strip() if isinstance(out.detail, str) else ""
                    return f"OK:verified:{meta}" + (f";p4={d}" if d else "")
            return _unknown_with_meta("NO_ROUTE_START", extra=f"autofix=fail;R={max_r}")

        # target 誘몃씪?고똿?대㈃: target 二쇰??먯꽌 routed 醫뚰몴 李얠븘??target_fix濡??ъ떆??
        if ts == 0 and ss != 0:
            t_fix = _nearest_routed_coord(idx=idx, x=target[0], y=target[1], max_r=max_r)
            if t_fix is not None:
                tx, ty, t_shard = t_fix
                out = r.respond_with_qc(start, (tx, ty), question=question, winners_only=True, retries=2)
                if out.status == "OK":
                    explain = f"OK after NO_ROUTE_TARGET auto-fix within R={max_r}."
                    meta = (
                        f"start=({start[0]},{start[1]})"
                        f";target=({target[0]},{target[1]})"
                        f";target_fix=({tx},{ty})"
                        f";shard_s={ss};shard_t=0;shard_fix={t_shard}"
                        f";retries=2;winners_only=1"
                        f";explain={explain}"
                    )
                    d = out.detail.strip() if isinstance(out.detail, str) else ""
                    return f"OK:verified:{meta}" + (f";p4={d}" if d else "")
            return _unknown_with_meta("NO_ROUTE_TARGET", extra=f"autofix=fail;R={max_r}")

        # ????誘몃씪?고똿?대㈃: 媛곴컖 二쇰??먯꽌 routed 李얜릺, ?????깃났?댁빞留?QC ?쒕룄
        if ss == 0 and ts == 0:
            s_fix = _nearest_routed_coord(idx=idx, x=start[0], y=start[1], max_r=max_r)
            t_fix = _nearest_routed_coord(idx=idx, x=target[0], y=target[1], max_r=max_r)
            if s_fix is not None and t_fix is not None:
                sx, sy, s_shard = s_fix
                tx, ty, t_shard = t_fix
                out = r.respond_with_qc((sx, sy), (tx, ty), question=question, winners_only=True, retries=2)
                if out.status == "OK":
                    explain = f"OK after NO_ROUTE_BOTH auto-fix within R={max_r}."
                    meta = (
                        f"start=({start[0]},{start[1]})"
                        f";start_fix=({sx},{sy})"
                        f";target=({target[0]},{target[1]})"
                        f";target_fix=({tx},{ty})"
                        f";shard_s=0;shard_t=0;shard_fix_s={s_shard};shard_fix_t={t_shard}"
                        f";retries=2;winners_only=1"
                        f";explain={explain}"
                    )
                    d = out.detail.strip() if isinstance(out.detail, str) else ""
                    return f"OK:verified:{meta}" + (f";p4={d}" if d else "")
            return _unknown_with_meta("NO_ROUTE_BOTH", extra=f"autofix=fail;R={max_r}")

        return _unknown_with_meta("UNKNOWN")

    # ??湲곕낯媛?OFF): 湲곗〈 ?숈옉 ?좎? ??UNKNOWN?쇰줈 ?④꺼??baseline ?섎?濡좎쓣 源⑥? ?딆쓬
    if ss == 0 and ts == 0:
        return _unknown_with_meta("NO_ROUTE_BOTH")
    if ss == 0:
        return _unknown_with_meta("NO_ROUTE_START")
    if ts == 0:
        return _unknown_with_meta("NO_ROUTE_TARGET")

    return _unknown_with_meta("UNKNOWN")
