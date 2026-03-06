import pytest
from src.phase2.png_tile import Tile
from src.phase2.png_index import EMPTY_PIXEL

def test_tile_default_empty():
    t = Tile.create(4, 3)
    assert t.get(0, 0) == EMPTY_PIXEL
    assert t.is_empty(3, 2) is True

def test_tile_set_and_get():
    t = Tile.create(2, 2)
    t.set(1, 1, 123)
    assert t.get(1, 1) == 123
    assert t.get(0, 0) == EMPTY_PIXEL

def test_tile_bounds():
    t = Tile.create(1, 1)
    with pytest.raises(IndexError):
        t.get(1, 0)
    with pytest.raises(IndexError):
        t.set(0, 1, 1)
