from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from math import exp
from pathlib import Path
from typing import Dict, Optional, Tuple, Literal, Any

from src.goal2.mathlock import get_mathlock


def round6(x: float) -> float:
    # Spec: round to 6 decimals at each function boundary.
    d = Decimal(str(x)).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
    return float(d)


def _dec_const(name: str) -> Decimal:
    ml = get_mathlock()
    c = ml["constants"].get(name)
    if c is None:
        raise RuntimeError(f"MathLock constant missing: {name}")
    if isinstance(c, int):
        return Decimal(c)
    if isinstance(c, str):
        return Decimal(c)
    raise RuntimeError(f"MathLock constant not numeric: {name}={c!r}")


Tier = Literal["A", "B", "C", "D"]
EvidenceType = Literal["primary", "secondary", "statement", "aggregation"]
Supports = Literal[1, -1]


@dataclass(frozen=True)
class Evidence:
    claim_key: str
    supports: Supports
    source_tier: Tier
    evidence_type: EvidenceType
    published_at: Optional[int]  # unix seconds; None allowed
    retrieval_at: int            # unix seconds; required
    source_url: str
    source_id: str


_weights_cache: Optional[Dict[str, Dict[str, Decimal]]] = None


def _load_weights_from_spec() -> Dict[str, Dict[str, Decimal]]:
    """Parse tier/type weights from the MathLock V2 spec text.

    We do NOT hardcode weights in code.
    If parsing fails or required weights are missing -> ABORT (raise).
    """
    global _weights_cache
    if _weights_cache is not None:
        return _weights_cache

    ml = get_mathlock()
    spec_path = Path(ml["spec_path"])
    text = spec_path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")

    # W_tier(A)=1.000000
    w_pat = r"W_tier\((A|B|C|D)\)\s*=\s*([0-9]+\.[0-9]{6})"
    # M_type(primary)=1.000000
    m_pat = r"M_type\((primary|secondary|statement|aggregation)\)\s*=\s*([0-9]+\.[0-9]{6})"

    tier_w: Dict[str, Decimal] = {}
    type_m: Dict[str, Decimal] = {}

    import re
    for m in re.finditer(w_pat, text):
        tier_w[m.group(1)] = Decimal(m.group(2))
    for m in re.finditer(m_pat, text):
        type_m[m.group(1)] = Decimal(m.group(2))

    required_tiers = ["A", "B", "C", "D"]
    required_types = ["primary", "secondary", "statement", "aggregation"]

    missing = [t for t in required_tiers if t not in tier_w] + [t for t in required_types if t not in type_m]
    if missing:
        raise RuntimeError(f"MathLock spec missing tier/type weights: {missing}")

    _weights_cache = {"tier": tier_w, "type": type_m}
    return _weights_cache


def time_decay(as_of_unix: int, published_at: Optional[int]) -> float:
    """Recency weight per MathLock Spec V2 §4."""
    tau_days = int(_dec_const("TAU_DAYS"))
    if published_at is None:
        days_old = 3650  # fixed penalty
    else:
        delta = max(0, int(as_of_unix) - int(published_at))
        days_old = delta // 86400
    return round6(exp(-days_old / float(tau_days)))


def source_weight(tier: Tier, evidence_type: EvidenceType) -> float:
    """Source reliability weight per MathLock Spec V2 §3."""
    w = _load_weights_from_spec()
    wt = w["tier"][tier]
    mt = w["type"][evidence_type]
    return float((wt * mt).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))


def score_evidence(e: Evidence, as_of_unix: int) -> float:
    """Score per evidence per MathLock Spec V2 §5.1."""
    sw = source_weight(e.source_tier, e.evidence_type)
    td = time_decay(as_of_unix, e.published_at)
    base = round6(sw * td)
    return round6(base * int(e.supports))


def aggregate_scores(evidences: Tuple[Evidence, ...], as_of_unix: int) -> Dict[str, Any]:
    """Aggregate S_plus/S_minus/S_net and independent_sources_plus per MathLock Spec V2 §5."""
    s_plus = 0.0
    s_minus = 0.0
    src_plus = set()

    for e in evidences:
        se = score_evidence(e, as_of_unix)
        if e.supports == 1:
            s_plus = round6(s_plus + se)
            src_plus.add(e.source_id)
        else:
            s_minus = round6(s_minus + abs(se))

    s_net = round6(s_plus - s_minus)
    active_conflict = (s_plus >= 0.750000) and (s_minus >= 0.750000)

    t_verified = float(_dec_const("T_verified"))
    t_provisional = float(_dec_const("T_provisional"))
    min_src_verified = int(_dec_const("MIN_SRC_VERIFIED"))
    min_src_provisional = int(_dec_const("MIN_SRC_PROVISIONAL"))

    if active_conflict:
        verdict = "DISPUTED"
    elif (s_net >= t_verified) and (len(src_plus) >= min_src_verified):
        verdict = "VERIFIED"
    elif (s_net >= t_provisional) and (len(src_plus) >= min_src_provisional):
        verdict = "PROVISIONAL"
    else:
        verdict = "RUMOR"

    confidence = confidence_from_snet(s_net)

    return {
        "S_plus": s_plus,
        "S_minus": s_minus,
        "S_net": s_net,
        "independent_sources_plus": len(src_plus),
        "active_conflict": active_conflict,
        "verdict": verdict,
        "confidence": confidence,
    }


def confidence_from_snet(s_net: float) -> float:
    """Confidence per MathLock Spec V2 §6.3."""
    denom = abs(s_net) + 1.0
    return round6(abs(s_net) / denom)
