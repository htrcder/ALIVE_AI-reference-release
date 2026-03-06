# src/phase2/safe_write.py
from __future__ import annotations

import os
from pathlib import Path


def _fsync_file(f) -> None:
    f.flush()
    os.fsync(f.fileno())


def _dir_fsync(path: Path) -> None:
    """
    Dir fsync (best effort):
    - POSIX: 디렉터리 핸들을 열어서 fsync
    - Windows: 디렉터리 fsync가 제한적일 수 있어 실패해도 예외로 터뜨리지 않는다.
    """
    try:
        d = os.open(str(path), os.O_RDONLY)
        try:
            os.fsync(d)
        finally:
            os.close(d)
    except Exception:
        # best-effort (명세는 dir_fsync 요구지만 OS 제약 고려)
        return


def atomic_write_bytes(final_path: Path, data: bytes) -> Path:
    """
    Safe-Write Protocol:
      Write(temp) -> fsync(temp) -> rename/replace(final) -> dir_fsync(parent)
    결과: final_path가 완전하게 교체되거나, 기존이 유지되거나(크래시 시 tmp만 남을 수 있음)

    temp 파일명은 deterministic 하게 고정: <final>.tmp
    """
    final_path = Path(final_path)
    final_path.parent.mkdir(parents=True, exist_ok=True)

    tmp_path = final_path.with_suffix(final_path.suffix + ".tmp")

    with open(tmp_path, "wb") as f:
        f.write(data)
        _fsync_file(f)

    # atomic replace
    os.replace(tmp_path, final_path)

    # dir fsync (best effort)
    _dir_fsync(final_path.parent)

    return final_path


def write_temp_only(final_path: Path, data: bytes) -> Path:
    """
    테스트/시뮬레이션 용:
    rename 전에 크래시 난 상황 = tmp만 남기기
    """
    final_path = Path(final_path)
    final_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = final_path.with_suffix(final_path.suffix + ".tmp")
    with open(tmp_path, "wb") as f:
        f.write(data)
        _fsync_file(f)
    return tmp_path
