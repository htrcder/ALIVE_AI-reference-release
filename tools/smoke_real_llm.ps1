$ErrorActionPreference = "Stop"

# 1) 더미 서버 실행 (백그라운드)
$proc = Start-Process -FilePath "python" -ArgumentList "tools\dummy_llm_server.py" -PassThru
Start-Sleep -Seconds 1

try {
    # 2) Opt-in ON
    $env:ALIVE_LLM="1"
    $env:ALIVE_LLM_ENDPOINT="http://127.0.0.1:8080"

    # 3) RealLLMClient 선택 확인
    python -c "from src.runtime.llm_client import get_llm_client; c=get_llm_client(replay=False); print(c.__class__.__name__)"

    # 4) 실제 호출 확인
    python -c "from src.runtime.llm_client import get_llm_client; c=get_llm_client(replay=False); print(c.generate({'meta':{'version':5},'nodes':[],'edges':[]}).text)"

    Write-Host "[PASS] smoke_real_llm"
}
finally {
    # 5) 서버 종료
    Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
}
