from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from src.goal1.goal1_paths import Goal1Paths
from src.goal2.claim_schema import ClaimPayload
from src.goal2.commit.write_validator import validate_goal2_write
from src.goal2.claim_schema import validate_claim_payload_size


@dataclass(frozen=True)
class SandboxWriteResult:
    wrote_count: int
    zbin_size_before: int
    zbin_size_after: int
    slots_size_before: int
    slots_size_after: int


def write_payloads_sandbox_noop(
    *,
    goal1_base_dir: Path,
    payloads: List[ClaimPayload],
) -> SandboxWriteResult:
    """
    IMPORTANT:
    - This does NOT implement real zbin framing.
    - It only proves 'append-only intent' in a sandbox by appending bytes.
    - Real SSOT commit must be done via Goal1 kernel later.
    """
    paths = Goal1Paths(goal1_base_dir)
    zbin = paths.zbin_path
    slots = paths.slots_path

    # Ensure files exist
    zbin.parent.mkdir(parents=True, exist_ok=True)
    zbin.touch(exist_ok=True)
    slots.touch(exist_ok=True)

    zb0 = zbin.stat().st_size
    sl0 = slots.stat().st_size

    # Hard validation gates before any write attempt
    for p in payloads:
        validate_goal2_write(p)
        validate_claim_payload_size(p)

    # NOOP append proof (sandbox only)
    with zbin.open("ab") as fz:
        for p in payloads:
            # deterministic minimal bytes (NOT SSOT format)
            fz.write((p["id"] + "\n").encode("utf-8"))

    with slots.open("ab") as fs:
        for p in payloads:
            fs.write((p["id"] + "\n").encode("utf-8"))

    zb1 = zbin.stat().st_size
    sl1 = slots.stat().st_size

    return SandboxWriteResult(
        wrote_count=len(payloads),
        zbin_size_before=zb0,
        zbin_size_after=zb1,
        slots_size_before=sl0,
        slots_size_after=sl1,
    )
