from __future__ import annotations

import json
import os
import re
import urllib.request
from typing import Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="ALIVE_AI LLM Server (Ollama Proxy)")

CIT_RE = re.compile(r"\[\[CIT:[^\]]+\]\]")


def _validate_request(obj: Dict[str, Any]) -> Dict[str, Any]:
    if "exportv5" not in obj:
        raise HTTPException(status_code=400, detail="missing exportv5")
    ev5 = obj["exportv5"]
    if not isinstance(ev5, dict) or "meta" not in ev5:
        raise HTTPException(status_code=400, detail="bad exportv5 shape")
    return ev5


def _ollama_chat(model: str, ollama_url: str, system: str, user_json: str, timeout_sec: float) -> str:
    """
    Calls Ollama /api/chat (non-stream).
    Docs: POST http://localhost:11434/api/chat with {model, messages, stream:false} :contentReference[oaicite:3]{index=3}
    """
    payload = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_json},
        ],
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        raw = resp.read().decode("utf-8", errors="replace")

    obj = json.loads(raw)
    # Ollama chat response typically includes: {"message":{"role":"assistant","content":"..."}, ...}
    msg = obj.get("message", {}) if isinstance(obj, dict) else {}
    content = msg.get("content", "") if isinstance(msg, dict) else ""
    return str(content or "")


@app.post("/llm")
async def llm_generate(req: Request):
    obj = await req.json()
    ev5 = _validate_request(obj)

    # Server policy knobs (env)
    ollama_url = os.environ.get("ALIVE_OLLAMA_URL", "http://127.0.0.1:11434")  # default bind/port :contentReference[oaicite:4]{index=4}
    model = os.environ.get("ALIVE_OLLAMA_MODEL", "llama3.2")
    timeout_sec = float(os.environ.get("ALIVE_OLLAMA_TIMEOUT", "8.0"))

    # v4.1 고정 규격: "JSON만" 주고, 응답은 FACT + CIT 최소 1개 강제
    # - 자연어 질문/대화로그 주입 금지: user content는 exportv5+policy JSON 문자열만
    ts = ev5["meta"].get("timestamp", 0)

    system = (
        "You are a deterministic renderer.\n"
        "Input will be a JSON object only. Do not ask questions.\n"
        "Output MUST be a single line starting with 'FACT:' and MUST include at least one citation tag like [[CIT:node0]].\n"
        "Do NOT output markdown. Do NOT output code fences.\n"
        "If uncertain, still output: FACT: UNKNOWN [[CIT:none]]\n"
    )

    user_obj = {
        "exportv5": ev5,
        "policy": {
            "assert_prefix": "FACT:",
            "cit_tag_format": "[[CIT:<claim_id>]]",
            "must_include_cit_tag": True,
            "do_not_use_external_text": True,
        },
    }
    user_json = json.dumps(user_obj, ensure_ascii=False)

    try:
        content = _ollama_chat(model=model, ollama_url=ollama_url, system=system, user_json=user_json, timeout_sec=timeout_sec)
    except Exception as e:
        # Ollama가 죽었거나 타임아웃: 커널이 fallback하도록 ERR
        return JSONResponse({"status": "ERR", "text": f"OLLAMA_FAILED:{type(e).__name__}"})

    # 최소 보정(서버에서): CIT 태그 누락이면 강제로 UNKNOWN으로 내려서 커널이 강등/경계 통과
        # 1) 한 줄로 정리
    content = (content or "").strip().replace("\r", " ").replace("\n", " ")

    # 2) FACT prefix 강제
    if not content.startswith("FACT:"):
        content = "FACT: UNKNOWN [[CIT:none]]"

    # 3) CIT 태그가 하나라도 있으면 "node0"로 정규화해서 안정화
    if CIT_RE.search(content) is not None:
        content = CIT_RE.sub("[[CIT:node0]]", content)
    else:
        # CIT가 없으면 UNKNOWN으로 강제(불변: boundary 위반은 통과 금지)
        content = "FACT: UNKNOWN [[CIT:none]]"  

    # 데모용 ts 힌트가 필요하면 여기서 붙일 수 있지만, 기본은 모델 출력 그대로 둔다.
    return JSONResponse({"status": "OK", "text": content})