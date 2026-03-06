$ErrorActionPreference = "Stop"

# Release Smoke는 환경변수 영향(Real Opt-in)을 받으면 안 된다.
Remove-Item Env:ALIVE_LLM -ErrorAction SilentlyContinue
Remove-Item Env:ALIVE_LLM_ENDPOINT -ErrorAction SilentlyContinue
Remove-Item Env:ALIVE_LLM_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:ALIVE_LLM_TIMEOUT -ErrorAction SilentlyContinue

python -m tools.extract_gate
python -m tools.knowledge_replay_gate
python -m tools.ext_done_gate
pytest -q
python -m tools.phase8_gate

Write-Host "[PASS] smoke_ext"
