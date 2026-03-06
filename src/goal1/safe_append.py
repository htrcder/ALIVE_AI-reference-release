from __future__ import annotations

import os
from pathlib import Path


def _dir_fsync(dir_path: Path) -> None:
    """
    Safe-Write Protocol의 dir_fsync 단계.

    NOTE (Windows):
    - Windows(Python/NTFS)에서는 일반적으로 디렉토리를 FD로 열어 fsync하는 것이
      표준 os.open 플래그로 안정적으로 지원되지 않는다(권한/플래그 제약).
    - 따라서 Goal1에서는 Windows 환경에서 dir_fsync를 '명시적으로 미지원'으로 정의하고,
      file fsync까지만 수행한다.
    - (Silent ignore 금지) -> 이 함수가 Windows에서 return 하는 것은 "명시적 스펙"이다.
    """
    if os.name == "nt":
        return

    fd = os.open(str(dir_path), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def safe_append_line(path: Path, line: str) -> None:
    if "\n" in line:
        raise ValueError("line must not contain newline; newline is appended automatically")

    path.parent.mkdir(parents=True, exist_ok=True)

    data = (line + "\n").encode("utf-8")

    fd = os.open(str(path), os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o644)
    try:
        n = os.write(fd, data)
        if n != len(data):
            raise OSError(f"partial write: {n}/{len(data)} bytes")
        os.fsync(fd)
    finally:
        os.close(fd)

    _dir_fsync(path.parent)
