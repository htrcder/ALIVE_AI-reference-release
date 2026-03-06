# tests/phase2/test_10_safe_write_tile_file.py
from pathlib import Path

from src.phase2.png_tile import Tile
from src.phase2.tile_file import save_tile, load_tile_or_none
from src.phase2.safe_write import write_temp_only


def test_atomic_save_and_load_roundtrip(tmp_path: Path):
    p = tmp_path / "theme__s0.bin"
    t = Tile.create(2, 2)
    t.set(0, 0, 123)
    t.set(1, 1, 999)

    save_tile(p, t)

    out = load_tile_or_none(p)
    assert out is not None
    assert out.width == 2 and out.height == 2
    assert out.get(0, 0) == 123
    assert out.get(1, 1) == 999


def test_crash_leaves_tmp_only_and_loader_ignores(tmp_path: Path):
    p = tmp_path / "theme__s0.bin"
    # rename 전 크래시 시뮬레이션: tmp만 남김
    write_temp_only(p, b"garbage-but-fsynced")

    # 최종 파일이 없으면 None (tmp는 무시)
    assert load_tile_or_none(p) is None

    # tmp는 존재할 수 있음
    tmp = p.with_suffix(p.suffix + ".tmp")
    assert tmp.exists()
