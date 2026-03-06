from pathlib import Path
from src.goal1.goal1_paths import Goal1Paths

from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads
from src.goal2.commit.real_commit import commit_payloads_via_goal1_zbin_slots


def test_append_only_file_sizes_monotonic(tmp_path: Path):
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)

    paths = Goal1Paths(base)

    # first commit
    drafts1 = segments_to_claimdrafts(
        segments=["alpha"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads1 = drafts_to_payloads(drafts1)
    commit_payloads_via_goal1_zbin_slots(goal1_base_dir=base, payloads=payloads1)

    z1 = paths.zbin_path.stat().st_size
    s1 = paths.slots_path.stat().st_size

    # second commit
    drafts2 = segments_to_claimdrafts(
        segments=["beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads2 = drafts_to_payloads(drafts2)
    commit_payloads_via_goal1_zbin_slots(goal1_base_dir=base, payloads=payloads2)

    z2 = paths.zbin_path.stat().st_size
    s2 = paths.slots_path.stat().st_size

    assert z2 >= z1
    assert s2 >= s1
    assert z2 > z1
    assert s2 > s1
