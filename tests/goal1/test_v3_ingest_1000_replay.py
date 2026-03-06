from pathlib import Path

from src.goal1.ingest_v1 import ingest_v1, IngestOK
from src.goal1.goal1_paths import Goal1Paths
from src.phase2.replay_index import SlotsLogReplay
from src.goal1.zbin_store import ZBinStore


def test_ingest_1000_and_replay(tmp_path: Path):
    base = tmp_path / "goal1"
    base.mkdir()

    for i in range(1000):
        r = ingest_v1(base, f"e{i}는 t{i%10}다")
        assert isinstance(r, IngestOK)

    paths = Goal1Paths(base)
    idx = SlotsLogReplay(paths.slots_path).replay()
    assert len(idx.slot_to_offset) == 1000

    zbin = ZBinStore(paths.zbin_path)
    for s in [1, 10, 100, 250, 500, 750, 900, 999, 1000, 42]:
        off = idx.get_offset(s)
        assert off is not None
        obj = zbin.read_obj_at_offset(off)
        assert obj is not None
        assert obj["slot"] == s
