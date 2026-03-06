from pathlib import Path
from src.goal1.goal1_paths import Goal1Paths
from src.phase2.replay_index import SlotsLogReplay

from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads
from src.goal2.commit.real_commit import commit_payloads_via_goal1_zbin_slots


def _scenario(base: Path):
    drafts = segments_to_claimdrafts(
        segments=["alpha", "beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads = drafts_to_payloads(drafts)
    commit_payloads_via_goal1_zbin_slots(goal1_base_dir=base, payloads=payloads)

    paths = Goal1Paths(base)
    idx = SlotsLogReplay(paths.slots_path).replay()
    # determinism proof: exact mapping
    return dict(idx.slot_to_offset)


def test_replay_consistency_goal2(tmp_path: Path):
    base1 = tmp_path / "run1" / "artifacts" / "goal1"
    base2 = tmp_path / "run2" / "artifacts" / "goal1"
    base1.mkdir(parents=True, exist_ok=True)
    base2.mkdir(parents=True, exist_ok=True)

    m1 = _scenario(base1)
    m2 = _scenario(base2)

    assert m1 == m2
