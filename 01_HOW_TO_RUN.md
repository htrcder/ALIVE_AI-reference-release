# How to Run (Reference Release)

**AI-generated documentation notice**  
This document and the current public reference-release folder structure were prepared through an AI-assisted workflow based on the author's direction. See `03_AI_ASSISTED_DISCLOSURE.md` for roles, scope, and limitations.

This guide provides a minimal way to inspect and run the included code/tests. Exact commands may vary by local OS, Python version, and shell (PowerShell/Bash).

## 1. Environment
Recommended:
- Python virtual environment (`venv`)
- Repository root as working directory

### Windows PowerShell example
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Generic fallback (if no requirements file)
Install dependencies used by the repository/tests as needed.

## 2. Run tests
### Full test run
```powershell
pytest -q
```

### Example targeted runs
```powershell
pytest -q tests/goal1
pytest -q tests/goal2
pytest -q tests/phase8
```

## 3. Run gate scripts (examples)
The repository includes gate/integrity scripts under `tools/`. Examples (depending on your local environment):

```powershell
python -m tools.phase8_gate
python -m tools.goal2_gate
```

If a script is unavailable in your local copy or branch, inspect `tools/` and `tests/` to determine the intended validation flow.

## 4. Important notes
- This release mixes **implemented code** and **spec/reference docs**.
- Passing tests in one environment does not automatically prove parity with every published spec document.
- For document authority and conflict handling, see `02_AUTHORITY_ORDER.md`.

## 5. Reproducibility-oriented usage
For serious verification work:
- record Python version / OS
- record exact commands
- archive test outputs
- compare replay-sensitive behaviors with identical inputs

This matches the overall deterministic / audit-oriented spirit of the project.
