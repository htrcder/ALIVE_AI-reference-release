from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

from src.phase8.translator import StrictTranslator

from src.phase8.translator import StrictTranslator
from src.phase8.real_reasoner import RealReasonerConfig, answer_with_phase4
from src.phase7.kernel import Kernel
from src.phase8.reasoner_adapter import ReasonerAdapter
from src.runtime.kernel_runner import KernelRunner
from src.phase8.translator import StrictTranslator
import os
from pathlib import Path



class _Handler(BaseHTTPRequestHandler):
    runner: KernelRunner

    def _send(self, code: int, body: Dict[str, Any]) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        if self.path != "/ask":
            self._send(404, {"status": "NOT_FOUND"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(data.decode("utf-8"))
        except Exception:
            self._send(400, {"status": "BAD_JSON"})
            return

        q = payload.get("question", "")
        timeout_ms = int(payload.get("timeout_ms", 2000))

        res = self.runner.ask(q, timeout_ms=timeout_ms)
        if res.status == "OK":
            self._send(200, {"status": "OK", "answer": res.answer})
            return
        self._send(200, {"status": "TIMEOUT"})

    def log_message(self, format: str, *args: object) -> None:
        # 테스트/실행 시 로그 노이즈 제거
        return


def serve(host: str = "127.0.0.1", port: int = 8000) -> None:
    # Phase8 Step1: adapter는 placeholder(OK:echo)
    
    adapter = ReasonerAdapter(translator=StrictTranslator())

    # 기본값: 기존 동작 유지(실연결 OFF)
    # 실연결: REAL_REASONER=1 + SPLIT_RULES_LOG 경로 제공
    if os.environ.get("REAL_REASONER") == "1":
        log_path = os.environ.get("SPLIT_RULES_LOG", "")
        if log_path:
            cfg = RealReasonerConfig(split_rules_log=Path(log_path))

            def _real(q: str) -> str:
                return answer_with_phase4(q, cfg=cfg)

            adapter = ReasonerAdapter(reasoner_fn=_real)
    k = Kernel(reasoner_adapter=adapter)
    runner = KernelRunner(k)
    runner.start()

     # handler에 runner 주입
    _Handler.runner = runner
    httpd = ThreadingHTTPServer((host, port), _Handler)
    httpd.serve_forever()


if __name__ == "__main__":
    serve()
