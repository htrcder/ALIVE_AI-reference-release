from __future__ import annotations

import argparse
import time
from typing import Dict, List, Tuple

from src.goal2.engine.goal2_entry import Goal2EngineConfig, select_claim
from src.goal2.scoring import Evidence


def _claim(cid: str):
    # ClaimPayload 최소 형태 (tests에서 쓰는 형태와 동일)
    return {
        "id": cid,
        "text": f"claim {cid}",
        "provenance": {
            "source_id": "x",
            "source_type": "text",
            "raw_bytes_hash": "00",
            "segment_hash": "00",
            "parser": "demo",
        },
        "time": {"observed_bucket": 0, "event_time": None},
        "label": "uncertain",
    }


def fixed_evidence_provider(
    claims: List[dict], as_of_unix: int
) -> Dict[str, Tuple[Evidence, ...]]:
    """
    런타임 전용 Evidence provider (SSOT write 금지).
    deterministic: 입력과 as_of_unix가 같으면 항상 동일 output.
    """
    # c1만 강하게 지지되게 만들어 MathLock path를 확인
    out: Dict[str, Tuple[Evidence, ...]] = {c["id"]: tuple() for c in claims}

    # claims 중 c1이 있을 때만 evidence 부여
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mathlock", action="store_true", help="Enable mathlock path (requires evidence)")
    ap.add_argument("--as-of", type=int, default=0, help="as_of_unix (0 = now)")
    args = ap.parse_args()

    as_of = args.as_of or int(time.time())

    claims = [_claim("c1"), _claim("c2"), _claim("c3")]

    cfg = Goal2EngineConfig(use_mathlock=bool(args.mathlock))

    if args.mathlock:
        res = select_claim(
            claims,
            as_of_unix=as_of,
            cfg=cfg,
            evidence_provider=fixed_evidence_provider,
        )
    else:
        res = select_claim(claims, as_of_unix=as_of, cfg=cfg)

    print(f"status={res.status}")
    print(f"selected_claim_id={res.selected_claim_id}")
    print(f"confidence={res.confidence}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
