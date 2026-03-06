from __future__ import annotations
from dataclasses import dataclass
from typing import Literal, Optional


@dataclass(frozen=True)
class EngineResult:
    status: Literal["OK", "UNKNOWN", "CONFLICT"]
    selected_claim_id: Optional[str]
    confidence: float
