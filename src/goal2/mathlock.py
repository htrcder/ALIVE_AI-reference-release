# src/goal2/mathlock.py
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List


class MathLockError(RuntimeError):
    pass


def _repo_root() -> Path:
    # <repo>/src/goal2/mathlock.py -> parents[2] == <repo>
    return Path(__file__).resolve().parents[2]


def find_mathlock_spec_path() -> str:
    """
    Deterministic search order:
      1) env GOAL2_MATHLOCK_SPEC
      2) repo-root candidates (fixed order):
         - Goal2_MathLock_Spec_V2.md
         - spec/Goal2_MathLock_Spec_V2.md
         - docs/Goal2_MathLock_Spec_V2.md
      3) else: ABORT
    """
    env = os.getenv("GOAL2_MATHLOCK_SPEC")
    if env:
        p = Path(env).expanduser().resolve()
        if not p.exists():
            raise MathLockError(f"GOAL2_MATHLOCK_SPEC set but missing: {p}")
        return str(p)

    root = _repo_root()
    candidates = [
        root / "Goal2_MathLock_Spec_V2.md",
        root / "spec" / "Goal2_MathLock_Spec_V2.md",
        root / "docs" / "Goal2_MathLock_Spec_V2.md",
    ]
    for p in candidates:
        if p.exists():
            return str(p)

    raise MathLockError("Goal2_MathLock_Spec_V2.md not found in allowed search paths")


def _parse_constants(md_text: str) -> Dict[str, Any]:
    """
    Minimal constant parser:
    - captures NAME = "string" | int | float-text
    - duplicates with different values -> ABORT

    NOTE:
    - We only accept identifiers that START with an uppercase letter.
      (Prevents accidentally capturing formula variables like 'days_old'.)
    """
    consts: Dict[str, Any] = {}
    text = md_text.replace("\r\n", "\n").replace("\r", "\n")

    pat = re.compile(
        r"""(?m)^[\-\*\s]*`?\s*([A-Z][A-Za-z0-9_]+)\s*=\s*(".*?"|[-+]?\d+\.\d+|[-+]?\d+)\s*`?\s*$"""
    )
    for m in pat.finditer(text):
        key = m.group(1)
        raw = m.group(2)

        if raw.startswith('"') and raw.endswith('"'):
            val: Any = raw[1:-1]
        elif "." in raw:
            val = raw  # keep exact decimal string (no float drift)
        else:
            val = int(raw)

        if key in consts and consts[key] != val:
            raise MathLockError(f"Conflicting constant '{key}': {consts[key]} vs {val}")
        consts[key] = val

    # inline backticks: `NAME = VALUE`
    pat2 = re.compile(r"`\s*([A-Z][A-Za-z0-9_]+)\s*=\s*([^`]+?)\s*`")
    for m in pat2.finditer(text):
        key = m.group(1)
        raw = m.group(2).strip()

        if raw.startswith('"') and raw.endswith('"'):
            val = raw[1:-1]
        elif re.fullmatch(r"[-+]?\d+\.\d+", raw):
            val = raw
        elif re.fullmatch(r"[-+]?\d+", raw):
            val = int(raw)
        else:
            val = raw

        if key in consts and consts[key] != val:
            raise MathLockError(f"Conflicting constant '{key}': {consts[key]} vs {val}")
        consts[key] = val

    return consts


def _parse_tiebreak_order(md_text: str) -> List[str]:
    """
    Extract section '## 8 ... Tie-break...' and its numbered list items '1) ...'
    """
    text = md_text.replace("\r\n", "\n").replace("\r", "\n")

    start = re.search(r"(?m)^##\s*8[)\.\s].*Tie-break", text)
    if not start:
        raise MathLockError("Tie-breakers section (8) not found")

    window = text[start.start() : start.start() + 4000]

    items: List[str] = []
    for m in re.finditer(r"(?m)^\s*\d+\)\s*(.+?)\s*$", window):
        items.append(m.group(1).strip())

    if not items:
        raise MathLockError("Tie-breaker list items not found under section 8")

    return items


def get_mathlock() -> dict:
    spec_path = find_mathlock_spec_path()
    md = Path(spec_path).read_text(encoding="utf-8")

    consts = _parse_constants(md)
    tiebreak = _parse_tiebreak_order(md)

    policy_version = consts.get("POLICY_VERSION")
    if policy_version is None or not isinstance(policy_version, str):
        raise MathLockError("POLICY_VERSION missing or not a string in MathLock spec")

    return {
        "policy_version": policy_version,
        "constants": consts,
        "tiebreak_order": tiebreak,
        "spec_path": spec_path,
    }
