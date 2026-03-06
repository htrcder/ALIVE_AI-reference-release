from __future__ import annotations

from pathlib import Path


def replay_slots(path: Path) -> dict[str, str]:
    """
    Goal1 slots log replay.

    규칙:
    - 포맷: PUT\tkey\tvalue / DEL\tkey
    - 모르는 라인 / 잘린 라인은 무시 (partial tail ignore)
    - append-only 가정
    """
    state: dict[str, str] = {}

    if not path.exists():
        return state

    with path.open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")

            parts = line.split("\t")

            if not parts:
                continue

            op = parts[0]

            if op == "PUT" and len(parts) == 3:
                _, k, v = parts
                state[k] = v

            elif op == "DEL" and len(parts) == 2:
                _, k = parts
                state.pop(k, None)

            else:
                # partial tail or invalid line → ignore
                continue

    return state
