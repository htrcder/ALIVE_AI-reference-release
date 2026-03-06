$ErrorActionPreference = "Stop"

python -m tools.cli --probe
python -m tools.cli "hello"

Write-Host "[PASS] smoke_cli"
