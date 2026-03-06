import random
from src.phase2.png_index import encode_pixel, decode_pixel, EMPTY_PIXEL


def test_empty_pixel_constant():
    assert EMPTY_PIXEL == 0
    assert decode_pixel(encode_pixel(0)) == 0


def test_roundtrip_random_values():
    for _ in range(10000):
        v = random.randint(0, 0xFFFFFFFF)
        assert decode_pixel(encode_pixel(v)) == v


def test_invalid_range():
    import pytest
    with pytest.raises(ValueError):
        encode_pixel(-1)
    with pytest.raises(ValueError):
        encode_pixel(0x1_0000_0000)
