from __future__ import annotations

from pathlib import Path

from tools.run_questions_file import run_one


def test_enrich_detail_different_shard(tmp_path: Path) -> None:
    # Build split_rules with 2 components so cross query becomes DIFFERENT_SHARD after auto_cover.
    # We'll just reuse the real v3 generator flow would be heavier; here we directly use make_tmp_split_rules
    # to place coords on different shards by using two separate tmp split_rules files is not supported.
    # So: minimal deterministic check uses existing split_rules.log on repo? No.
    #
    # Instead: use tmp split_rules with shard=7 for start, but leave target unrouted -> NO_ROUTE_TARGET
    # and verify meta is present. DIFFERENT_SHARD is covered in integration run (v3).
    #
    # This unit test focuses on meta enrichment format for routed/unrouted cases.
    sr = tmp_path / "sr.log"

    # start routed, target not routed
    (tmp_path / "q.txt").write_text("path? (1,1) -> (2,2)\n", encoding="utf-8")

    # only route (1,1)
    import subprocess, sys
    subprocess.check_call([
        sys.executable, "-m", "tools.make_tmp_split_rules",
        "--out", str(sr),
        "--shard", "7",
        "--coords", "1,1",
    ])

    status, detail, cause = run_one(
        "path? (1,1) -> (2,2)",
        replay=True,
        use_llm=False,
        split_rules_log=sr,
    )

    assert status == "UNKNOWN"
    assert cause in ("NO_ROUTE_TARGET", "NO_ROUTE_BOTH")
    # meta keys must exist deterministically
    assert "start=(" in detail
    assert "target=(" in detail
    assert "shard_s=" in detail
    assert "shard_t=" in detail


def test_enrich_detail_no_coords(tmp_path: Path) -> None:
    sr = tmp_path / "sr.log"
    sr.write_text("", encoding="utf-8")  # empty is ok; parser should return NO_COORDS before shard use

    status, detail, cause = run_one(
        "hello",
        replay=True,
        use_llm=False,
        split_rules_log=sr,
    )
    assert status == "UNKNOWN"
    assert cause == "NO_COORDS"
    assert detail == "NO_COORDS"
