from pathlib import Path

from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads
from src.goal2.commit.sandbox_writer import write_payloads_sandbox_noop


def test_sandbox_writer_appends(tmp_path: Path):
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)

    drafts = segments_to_claimdrafts(
        segments=["alpha", "beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads = drafts_to_payloads(drafts)

    r = write_payloads_sandbox_noop(goal1_base_dir=base, payloads=payloads)

    assert r.wrote_count == 2
    assert r.zbin_size_after > r.zbin_size_before
    assert r.slots_size_after > r.slots_size_before
