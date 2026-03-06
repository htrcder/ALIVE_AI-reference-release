from __future__ import annotations

from src.goal2.ingest.fixture_text_parser import parse_fixture_text_bytes
from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts


def _drafts_to_tuple(drafts) -> tuple:
    # ClaimDraft는 dataclass라 가정(현재 구현 기준). repr/tuple로 비교.
    return tuple(
        (
            d.claim_text,
            d.source_id,
            d.source_type,
            d.raw_bytes_hash,
            d.segment_hash,
            d.parser,
            d.observed_bucket,
            d.event_time,
            d.label,
        )
        for d in drafts
    )


def test_g16_web_ingest_determinism_fixture_bytes_to_claimdrafts_is_stable() -> None:
    fixture_bytes = (
        b"RFC20 TEST FIXTURE\n"
        b"Line A\n"
        b"\n"
        b"Line B  \n"
        b"Line C\n"
    )

    r1 = parse_fixture_text_bytes(b=fixture_bytes)
    drafts1 = segments_to_claimdrafts(
        segments=r1.segments,
        source_id="fixture:web:rfc20",
        source_type="web",
        parser="fixture_text_v1",
        raw_bytes_hash=r1.raw_bytes_hash,
        observed_bucket=123,
        event_time=None,
        default_label="uncertain",
    )

    r2 = parse_fixture_text_bytes(b=fixture_bytes)
    drafts2 = segments_to_claimdrafts(
        segments=r2.segments,
        source_id="fixture:web:rfc20",
        source_type="web",
        parser="fixture_text_v1",
        raw_bytes_hash=r2.raw_bytes_hash,
        observed_bucket=123,
        event_time=None,
        default_label="uncertain",
    )

    assert r1.raw_bytes_hash == r2.raw_bytes_hash
    assert r1.segments == r2.segments
    assert _drafts_to_tuple(drafts1) == _drafts_to_tuple(drafts2)