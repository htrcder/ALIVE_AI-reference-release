from pathlib import Path

from src.goal1.goal1_paths import Goal1Paths
from src.goal2.ingest.segments_to_claimdrafts import segments_to_claimdrafts
from src.goal2.ingest.draft_to_payload import drafts_to_payloads
from src.goal2.commit.plan_builder import build_commit_plan_dry_run


def test_dry_run_commit_plan_does_not_touch_ssot(tmp_path: Path):
    # Gate 원칙: 실제 SSOT를 건드리지 말고, 샌드박스(tmp_path)에서 증명한다. :contentReference[oaicite:1]{index=1}
    base = tmp_path / "artifacts" / "goal1"
    base.mkdir(parents=True, exist_ok=True)

    # fake SSOT files (empty but exist)
    (base / "zshard_goal1.zbin").write_bytes(b"")
    (base / "slots_goal1.log").write_bytes(b"")
    (base / "turns_goal1.log").write_bytes(b"")

    paths = Goal1Paths(base)
    zbin = paths.zbin_path
    slots = paths.slots_path

    z0 = zbin.stat().st_size
    s0 = slots.stat().st_size

    drafts = segments_to_claimdrafts(
        segments=["alpha", "beta"],
        source_id="example.com",
        source_type="url",
        parser="parser@1",
        raw_bytes_hash="c" * 64,
        observed_bucket=0,
    )
    payloads = drafts_to_payloads(drafts)

    plan = build_commit_plan_dry_run(payloads)
    assert plan.mode == "dry_run"
    assert len(plan.payloads) == 2

    # No-write proof: file sizes unchanged
    z1 = zbin.stat().st_size
    s1 = slots.stat().st_size
    assert z1 == z0
    assert s1 == s0
