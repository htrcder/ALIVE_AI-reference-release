from pathlib import Path

from src.goal1.ingest_v1 import ingest_v1, IngestOK
from src.goal1.goal1_paths import Goal1Paths
from src.goal1.zbin_format import iter_frames


def test_zbin_tail_truncate_ignored(tmp_path: Path):
    base = tmp_path / "goal1"
    base.mkdir()

    # 프레임 2개 생성
    r1 = ingest_v1(base, "a는 b다")
    r2 = ingest_v1(base, "c는 d다")
    assert isinstance(r1, IngestOK)
    assert isinstance(r2, IngestOK)

    paths = Goal1Paths(base)
    raw = paths.zbin_path.read_bytes()

    # 마지막 프레임(2번째)만 꼬리 일부를 잘라 partial tail 생성
    assert len(raw) > 20
    truncated = raw[:-3]

    frames = list(iter_frames(truncated))

    # 2번째 프레임은 깨졌으니 무시되고, 1번째 프레임은 살아있어야 한다.
    assert len(frames) == 1
    off, obj = frames[0]
    assert off == 0
    assert obj["slot"] == 1
