from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads


def test_segments_to_payloads_smoke():
    drafts = segments_to_claimdrafts(
        segments=["alpha", "beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads = drafts_to_payloads(drafts)
    assert len(payloads) == 2
    assert payloads[0]["text"] == "alpha"
    assert payloads[0]["provenance"]["source_id"] == "example.com"
