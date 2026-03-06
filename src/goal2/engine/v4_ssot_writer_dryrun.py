from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict


@dataclass(frozen=True)
class DryRunWriteResult:
    would_append: int
    preview: List[Dict]


def ssot_append_dryrun(claims: List[Dict]) -> DryRunWriteResult:
    # Step4-A: NEVER write to disk. Only report what would be appended.
    return DryRunWriteResult(would_append=len(claims), preview=list(claims)[:3])
