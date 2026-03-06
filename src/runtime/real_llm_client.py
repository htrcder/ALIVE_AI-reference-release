from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Optional

from src.runtime.llm_client import LLMResult, validate_exportv5


@dataclass(frozen=True)
class RealLLMConfig:
    endpoint: str
    timeout_sec: float = 5.0
    api_key_env: str = "ALIVE_LLM_API_KEY"
    header_key_name: str = "Authorization"
    header_key_prefix: str = "Bearer "


class RealLLMClient:
    """
    Real LLM client (HTTP POST).
    불변식:
    - 입력은 ExportV5 JSON만
    - replay 경로에서 호출 금지(상위에서 보장)
    - 실패 시 Abort가 아니라, 상위에서 fallback 처리하도록 예외를 던진다(AbortError는 금지)
    """

    def __init__(self, cfg: RealLLMConfig) -> None:
        self._cfg = cfg

    def generate(self, exportv5: Dict[str, Any]) -> LLMResult:
        validate_exportv5(exportv5)

        payload = {
            "exportv5": exportv5,
            # v4.1: 모델이 반드시 따라야 하는 최소 규격(서버가 프롬프트로 사용)
            "policy": {
                "must_include_cit_tag": True,
                "assert_prefix": "FACT:",
                "cit_tag_format": "[[CIT:<claim_id>]]",
            },
        }

        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        headers = {
            "Content-Type": "application/json; charset=utf-8",
        }

        key = os.environ.get(self._cfg.api_key_env, "").strip()
        if key:
            headers[self._cfg.header_key_name] = f"{self._cfg.header_key_prefix}{key}"

        req = urllib.request.Request(
            self._cfg.endpoint,
            data=data,
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self._cfg.timeout_sec) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            # 네트워크/타임아웃은 deterministic fallback으로 보내기 위해 예외로 올림
            raise RuntimeError(f"REAL_LLM_REQUEST_FAILED:{type(e).__name__}") from e

        try:
            obj = json.loads(raw)
        except Exception as e:
            raise RuntimeError("REAL_LLM_BAD_JSON") from e

        # 응답 규격: {"status":"OK","text":"..."}
        status = str(obj.get("status", "ERR"))
        text = str(obj.get("text", ""))

        if status != "OK":
            raise RuntimeError(f"REAL_LLM_STATUS:{status}")

        return LLMResult(status="OK", text=text)