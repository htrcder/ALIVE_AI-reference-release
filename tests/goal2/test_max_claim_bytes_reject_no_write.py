from pathlib import Path
from src.goal1.goal1_paths import Goal1Paths

from src.goal2.claim_draft import ClaimDraft
from src.goal2.ingest.draft_to_payload import draft_to_payload
from src.goal2.commit.real_commit import commit_payloads_via_goal1_zbin_slots


def test_oversize_claim_rejects_and_no_write(tmp_path: Path):
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)
    paths = Goal1Paths(base)
    paths.zbin_path.parent.mkdir(parents=True, exist_ok=True)
    paths.zbin_path.touch(exist_ok=True)
    paths.slots_path.touch(exist_ok=True)

    z0 = paths.zbin_path.stat().st_size
    s0 = paths.slots_path.stat().st_size

    huge = "x" * 10000  # definitely > 4096 bytes once wrapped
    d = ClaimDraft(
        claim_text=huge,
        source_id="example.com",
        source_type="url",
        raw_bytes_hash="c" * 64,
        segment_hash="d" * 64,
        parser="parser@1",
        observed_bucket=0,
        event_time=None,
        label="uncertain",
    )

    # Reject occurs here (ValueError) before any commit attempt
    try:
        _ = draft_to_payload(d)
        assert False, "expected oversize claim to raise"
    except ValueError:
        pass

    # SSOT unchanged
    z1 = paths.zbin_path.stat().st_size
    s1 = paths.slots_path.stat().st_size
    assert z1 == z0
    assert s1 == s0
