from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Optional


class AbortError(RuntimeError):
    pass


def validate_exportv5(payload: Dict[str, Any]) -> None:
    # 최상위 키 제한
    allowed_top = {"meta", "nodes", "edges"}
    top_keys = set(payload.keys())
    if top_keys != allowed_top:
        raise AbortError(f"ExportV5 top-level keys must be exactly {sorted(allowed_top)}")

    # 금지 키(혹시라도 meta 내부/중첩에도 들어오면 차단)
    banned = {
        "question", "raw", "snippet", "html", "text", "body", "content",
        "evidence", "transcript", "prompt"
    }

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(k, str) and k in banned:
                    raise AbortError(f"banned key in ExportV5: {k}")
                walk(v)
        elif isinstance(obj, list):
            for it in obj:
                walk(it)

    walk(payload)

    # meta 내부 키 제한 (ExportV5 고정 스키마)
    meta = payload.get("meta")
    if not isinstance(meta, dict):
        raise AbortError("ExportV5.meta must be an object")

    allowed_meta = {"timestamp", "shard_origin", "search_depth"}
    meta_keys = set(meta.keys())
    if meta_keys != allowed_meta:
        raise AbortError(
            f"ExportV5.meta keys must be exactly {sorted(allowed_meta)} (got {sorted(meta_keys)})"
        )

    # meta 필드 타입 최소 검증
    if not isinstance(meta.get("timestamp"), int):
        raise AbortError("ExportV5.meta.timestamp must be int")
    if not isinstance(meta.get("shard_origin"), str):
        raise AbortError("ExportV5.meta.shard_origin must be str")
    if not isinstance(meta.get("search_depth"), int):
        raise AbortError("ExportV5.meta.search_depth must be int")


@dataclass(frozen=True)
class LLMResult:
    status: str  # "OK"
    text: str


class MockLLMClient:
    """
    레거시(Phase8) 안정성용 Mock.
    - 기존 kernel+translator gate가 기대하는 answer 포맷을 유지해야 한다.
    """
    def generate(self, exportv5: Dict[str, Any]) -> LLMResult:
        validate_exportv5(exportv5)
        m = exportv5["meta"]
        return LLMResult(status="OK", text=f"LLM_OK:ts={m['timestamp']}")

class MockLLMClientV41:
    """
    v4.1 Gate용 Mock.
    - Citation Boundary를 통과하기 위해 [[CIT:...]]를 반드시 포함한다.
    """
    def generate(self, exportv5: Dict[str, Any]) -> LLMResult:
        validate_exportv5(exportv5)
        m = exportv5["meta"]
        cit = "node0"
        txt = f"FACT: OK(ts={m['timestamp']}) [[CIT:{cit}]]"
        return LLMResult(status="OK", text=txt)


class RealLLMClient:
    """
    Step6: '옵트인' 실 LLM 클라이언트.
    - 기본은 비활성(환경변수로만 켜짐)
    - 입력은 ExportV5만 허용(validate_exportv5)
    - 네트워크 실패/timeout 등은 UNKNOWN으로 안전하게 폴백(상태 변경 없음)
    - 테스트에서는 _call_endpoint를 monkeypatch해서 네트워크 없이 통과시킨다.
    """

    def __init__(self, *, endpoint: str, api_key: Optional[str] = None, timeout_s: float = 10.0) -> None:
        self._endpoint = endpoint
        self._api_key = api_key
        self._timeout_s = timeout_s

    def generate(self, exportv5: Dict[str, Any]) -> LLMResult:
        validate_exportv5(exportv5)

        try:
            text = self._call_endpoint(exportv5)
            if not isinstance(text, str) or not text:
                return LLMResult(status="OK", text="UNKNOWN")
            return LLMResult(status="OK", text=text)
        except AbortError:
            raise
        except Exception:
            # 안정성 우선: 네트워크/파싱/기타 실패는 UNKNOWN
            return LLMResult(status="OK", text="UNKNOWN")

    def _call_endpoint(self, exportv5: Dict[str, Any]) -> str:
        """
        실제 호출부.
        - 기본 구현: HTTP POST JSON
        - 테스트에서는 이 메서드를 monkeypatch로 대체한다.
        """
        body = json.dumps({"exportv5": exportv5}).encode("utf-8")
        req = urllib.request.Request(self._endpoint, data=body, method="POST")
        req.add_header("Content-Type", "application/json; charset=utf-8")
        if self._api_key:
            req.add_header("Authorization", f"Bearer {self._api_key}")

        with urllib.request.urlopen(req, timeout=self._timeout_s) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        data = json.loads(raw)

        # 응답 스키마는 최소 요구만: {"text": "..."} 또는 {"result": {"text":"..."}}
        if isinstance(data, dict):
            if isinstance(data.get("text"), str):
                return data["text"]
            r = data.get("result")
            if isinstance(r, dict) and isinstance(r.get("text"), str):
                return r["text"]

        return "UNKNOWN"


def get_llm_client(*, replay: bool) -> object:
    """
    런타임 선택자.
    규칙:
    - replay=True면 무조건 Mock 반환 (LLM 호출 0회 보장)
    - replay=False && ALIVE_LLM=1 이면 Real 사용 (endpoint 필수)
    - 그 외는 Mock
    """
    if replay:
        return MockLLMClient()

    if os.getenv("ALIVE_LLM", "0") != "1":
        return MockLLMClient()

    endpoint = os.getenv("ALIVE_LLM_ENDPOINT", "").strip()
    if not endpoint:
        # 실 LLM을 켰는데 endpoint가 없으면, silent fallback 대신 명시적으로 Mock로 고정
        # (네트워크/외부 의존 없이 안정성을 우선)
        return MockLLMClient()

    api_key = os.getenv("ALIVE_LLM_API_KEY", None)
    timeout_s = float(os.getenv("ALIVE_LLM_TIMEOUT", "10.0"))
    return RealLLMClient(endpoint=endpoint, api_key=api_key, timeout_s=timeout_s)
