from __future__ import annotations

import os
from contextlib import contextmanager

from src.agent import explain, ReasonerOutput
from src.runtime.llm_client import get_llm_client


def _fail(msg: str) -> None:
    print(f"[FAIL] {msg}")
    raise SystemExit(1)


def _ok(msg: str) -> None:
    print(f"[OK] {msg}")


def _min_exportv5():
    return {"meta": {"timestamp": 0, "shard_origin": "min", "search_depth": 0}, "nodes": [], "edges": []}



@contextmanager
def _env_off_real_llm():
    """
    Release gate는 '기본값=Mock' 기준으로 고정돼야 한다.
    사용자가 쉘에서 ALIVE_LLM=1을 켜놔도, 이 Gate는 영향을 받으면 안 된다.
    """
    keys = ["ALIVE_LLM", "ALIVE_LLM_ENDPOINT", "ALIVE_LLM_API_KEY", "ALIVE_LLM_TIMEOUT"]
    old = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            if k in os.environ:
                del os.environ[k]
        yield
    finally:
        # 원상복구
        for k, v in old.items():
            if v is None:
                if k in os.environ:
                    del os.environ[k]
            else:
                os.environ[k] = v


def gate_ext_done() -> None:
    exportv5 = _min_exportv5()

    # 1) Explanation Layer: replay=True면 무조건 템플릿(외부호출 0)이어야 함
    out = explain(
        exportv5,
        ReasonerOutput(status="OK", detail=""),
        replay=True,
        use_llm=True,
        llm=get_llm_client(replay=True),
    )
    if not out.startswith("OK("):
        _fail("explain replay template not OK(...)")
    _ok("explain replay: template OK")

    # 2) default는 env와 무관하게 'Mock deterministic' 기준으로 PASS 고정
    with _env_off_real_llm():
        llm = get_llm_client(replay=False)
        r = llm.generate(exportv5)
        if not getattr(r, "text", "").startswith("LLM_OK"):
            _fail("default llm client is not mock or output not deterministic")
    _ok("default llm client: mock deterministic")

    # 3) UNKNOWN 경로도 템플릿으로 안정 반환
    out2 = explain(
        exportv5,
        ReasonerOutput(status="UNKNOWN", detail="NO_COORDS"),
        replay=True,
        use_llm=True,
        llm=get_llm_client(replay=True),
    )
    if not out2.startswith("UNKNOWN:"):
        _fail("unknown template not UNKNOWN:*")
    _ok("unknown path: stable template")


def main() -> None:
    gate_ext_done()
    print("[PASS] ext_done_gate")


if __name__ == "__main__":
    main()
