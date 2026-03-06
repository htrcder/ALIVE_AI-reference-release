from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Iterator, Optional, Tuple

from src.goal1.zbin_format import iter_frames, pack_frame


class ZBinStore:
    """
    V3 전용 zbin store:
    - append-only framing
    - fsync(파일) 보장
    - partial tail은 reader가 무시 (iter_frames)
    """

    def __init__(self, path: Path):
        self.path = Path(path)

    def append_obj(self, obj: Dict[str, Any]) -> int:
        self.path.parent.mkdir(parents=True, exist_ok=True)

        frame = pack_frame(obj)

        # append and return starting offset
        with open(self.path, "ab") as f:
            off = f.tell()
            f.write(frame)
            f.flush()
            os.fsync(f.fileno())
        return off

    def read_obj_at_offset(self, offset: int) -> Optional[Dict[str, Any]]:
        if not self.path.exists():
            return None
        data = self.path.read_bytes()
        for off, obj in iter_frames(data):
            if off == offset:
                return obj
        return None

    def iter_objs(self) -> Iterator[Tuple[int, Dict[str, Any]]]:
        if not self.path.exists():
            return iter(())
        data = self.path.read_bytes()
        return iter_frames(data)
