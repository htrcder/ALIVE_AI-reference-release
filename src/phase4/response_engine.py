from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from src.phase4.qc import QCResult


@dataclass(frozen=True)
class Response:
    status: str   # "OK" or "UNKNOWN"
    detail: str


class ResponseEngine:
    """
    QC 결과를 사용자 응답 레벨로 변환
    기존 Reasoner/QC 로직은 변경하지 않는다.
    """

    @staticmethod
    def from_qc(qc: QCResult) -> Response:
        if qc.ok:
            return Response(status="OK", detail="verified")
        if qc.missing_link is None:
            return Response(status="UNKNOWN", detail=qc.reason)
        return Response(status="UNKNOWN", detail=f"{qc.reason}:{qc.missing_link[0]},{qc.missing_link[1]}")
