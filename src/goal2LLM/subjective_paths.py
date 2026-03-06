from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Goal3SubjectivePaths:
    """
    Subjective Memory Layer (SML) 전용 SSOT namespace.
    - payload SSOT: goal3_subjective.zbin
    - history SSOT: goal3_subjective_slots.log
    """
    base: Path

    @property
    def zbin_path(self) -> Path:
        return self.base / "goal3_subjective.zbin"

    @property
    def slots_path(self) -> Path:
        return self.base / "goal3_subjective_slots.log"