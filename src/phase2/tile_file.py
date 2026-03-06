import struct
import zlib
from pathlib import Path
from typing import Optional

from phase2.png_tile import Tile
from phase2.safe_write import atomic_write_bytes


MAGIC = b"TILEv2\0"
HEADER_FMT = "<8sIII"
HEADER_SIZE = struct.calcsize(HEADER_FMT)


class TileCorruptError(RuntimeError):
    pass


def save_tile(path: Path, tile: Tile) -> Path:
    magic8 = MAGIC.ljust(8, b"\0")

    header_zero = struct.pack(
        HEADER_FMT,
        magic8,
        tile.width,
        tile.height,
        0,
    )

    payload = bytes(tile.buf)
    crc = zlib.crc32(header_zero + payload) & 0xFFFFFFFF

    header = struct.pack(
        HEADER_FMT,
        magic8,
        tile.width,
        tile.height,
        crc,
    )

    data = header + payload
    return atomic_write_bytes(path, data)


def load_tile_or_none(path: Path) -> Optional[Tile]:
    if not path.exists():
        return None

    data = path.read_bytes()

    if len(data) < HEADER_SIZE:
        raise TileCorruptError("file too small")

    magic, w, h, crc = struct.unpack(HEADER_FMT, data[:HEADER_SIZE])

    if magic.rstrip(b"\0") != MAGIC.rstrip(b"\0"):
        raise TileCorruptError("bad magic")

    expected_size = HEADER_SIZE + (w * h * 4)
    if len(data) != expected_size:
        raise TileCorruptError("size mismatch")

    header_zero = struct.pack(
        HEADER_FMT,
        MAGIC.ljust(8, b"\0"),
        w,
        h,
        0,
    )

    payload = data[HEADER_SIZE:]
    calc_crc = zlib.crc32(header_zero + payload) & 0xFFFFFFFF

    if calc_crc != crc:
        raise TileCorruptError("CRC mismatch")

    tile = Tile.create(w, h)
    tile.buf[:] = payload
    return tile
