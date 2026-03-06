from pathlib import Path

from src.goal1.goal1_paths import Goal1Paths
from src.goal1.zbin_store import ZBinStore
from src.phase2.replay_index import SlotsLogReplay

from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads
from src.goal2.commit.real_commit import commit_payloads_via_goal1_zbin_slots


def test_real_commit_roundtrip_replay(tmp_path: Path):
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)

    # make payloads
    drafts = segments_to_claimdrafts(
        segments=["alpha", "beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads = drafts_to_payloads(drafts)

    # commit to sandbox ssot
    ok = commit_payloads_via_goal1_zbin_slots(goal1_base_dir=base, payloads=payloads)
    assert ok.wrote_count == 2

    paths = Goal1Paths(base)

    # replay slots -> offsets
    idx = SlotsLogReplay(paths.slots_path).replay()
    assert len(idx.slot_to_offset) == 2

    # offsets should resolve to frames in zbin
    z = ZBinStore(paths.zbin_path)

    for slot, off in idx.slot_to_offset.items():
        obj = z.read_obj_at_offset(off)
        assert obj is not None
        assert obj.get("t") == "GOAL2_CLAIM"
        assert obj.get("slot") == slot
        claim = obj.get("claim")
        assert isinstance(claim, dict)
        assert "id" in claim
        assert "text" in claim
