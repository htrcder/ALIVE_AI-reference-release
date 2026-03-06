from __future__ import annotations

from .v4_claimize_v1 import claimize_v1
from .v4_ssot_writer_dryrun import ssot_append_dryrun, DryRunWriteResult


def pipeline_dryrun(text: str) -> DryRunWriteResult:
    claims = claimize_v1(text)
    return ssot_append_dryrun(claims)
