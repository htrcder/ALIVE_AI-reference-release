from __future__ import annotations

from typing import Dict, List, Tuple

from src.goal2.engine.goal2_entry import Goal2EngineConfig
from src.goal2.scoring import Evidence
from src.phase8.reasoner_adapter import ReasonerAdapter


def _claim(cid: str):
    return {
        "id": cid,
        "text": f"claim {cid}",
        "provenance": {
            "source_id": "x",
            "source_type": "text",
            "raw_bytes_hash": "00",
            "segment_hash": "00",
            "parser": "unit",
        },
        "time": {"observed_bucket": 0, "event_time": None},
        "label": "uncertain",
    }


def fixed_evidence_provider(
    claims: List[dict], as_of_unix: int
) -> Dict[str, Tuple[Evidence, ...]]:
    out: Dict[str, Tuple[Evidence, ...]] = {c["id"]: tuple() for c in claims}
    ids = {c["id"] for c in claims}
    if "c1" in ids:
        e1 = Evidence(
            claim_key="c1",
            supports=1,
            source_tier="A",
            evidence_type="primary",
            published_at=as_of_unix,
            retrieval_at=as_of_unix,
            source_url="https://a.example",
            source_id="a.example",
        )
        e2 = Evidence(
            claim_key="c1",
            supports=1,
            source_tier="A",
            evidence_type="primary",
            published_at=as_of_unix,
            retrieval_at=as_of_unix,
            source_url="https://b.example",
            source_id="b.example",
        )
        out["c1"] = (e1, e2)
    return out


def test_e2e_deterministic_without_evidence():
    as_of = 1_700_000_000
    claims = [_claim("c1"), _claim("c2"), _claim("c3")]
    ra = ReasonerAdapter(goal2_cfg=Goal2EngineConfig(use_mathlock=False))

    r1 = ra.select_goal2_claim(claims, as_of_unix=as_of)
    r2 = ra.select_goal2_claim(claims, as_of_unix=as_of)

    assert r1 == r2


def test_e2e_deterministic_with_fixed_evidence_mathlock_on():
    as_of = 1_700_000_000
    claims = [_claim("c1"), _claim("c2"), _claim("c3")]
    ra = ReasonerAdapter(goal2_cfg=Goal2EngineConfig(use_mathlock=True))

    r1 = ra.select_goal2_claim(claims, as_of_unix=as_of, evidence_provider=fixed_evidence_provider)
    r2 = ra.select_goal2_claim(claims, as_of_unix=as_of, evidence_provider=fixed_evidence_provider)

    assert r1 == r2
    assert "c1" in r1  # MathLock evidence를 c1에만 줬으니 c1이 선택되는지 확인(문자열 기반)
