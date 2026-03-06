from pathlib import Path
import pytest

from src.phase2.png_tile import Tile
from src.phase2.tile_file import save_tile, load_tile_or_none, TileCorruptError


def test_tile_crc_detects_corruption(tmp_path: Path):
    p = tmp_path / "tile.bin"

    t = Tile.create(2, 2)
    t.set(0, 0, 123)
    save_tile(p, t)

    data = bytearray(p.read_bytes())
    data[-1] ^= 0xFF  # 마지막 바이트 손상
    p.write_bytes(data)

    with pytest.raises(TileCorruptError):
        load_tile_or_none(p)
