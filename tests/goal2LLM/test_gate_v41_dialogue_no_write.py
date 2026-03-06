from __future__ import annotations

from pathlib import Path

from src.agent import ReasonerOutput, explain_v4_1
from src.goal1.goal1_paths import Goal1Paths


def _min_exportv5():
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}


def test_gate_d_dialogue_no_write(tmp_path: Path) -> None:
    base = tmp_path
    paths = Goal1Paths(base)
    paths.zbin_path.parent.mkdir(parents=True, exist_ok=True)
    paths.zbin_path.touch(exist_ok=True)
    paths.slots_path.touch(exist_ok=True)

    z0 = paths.zbin_path.stat().st_size
    s0 = paths.slots_path.stat().st_size

    # v4.1 explain은 write를 수행하지 않아야 한다.
    _ = explain_v4_1(_min_exportv5(), ReasonerOutput(status="OK", detail="verified"), replay=False, use_llm=False, llm=None)

    z1 = paths.zbin_path.stat().st_size
    s1 = paths.slots_path.stat().st_size
    assert z1 == z0
    assert s1 == s0