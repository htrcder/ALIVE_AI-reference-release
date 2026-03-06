# tools/run_evalset.py
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

# We reuse the existing CLI entry to avoid behavior divergence.
import subprocess
import sys


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            raise SystemExit(f"[FAIL] JSONL parse error {path}:{i}: {e}") from e
        out.append(obj)
    return out


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def run_one(question_text: str, replay: bool = True) -> Dict[str, Any]:
    # We call the CLI in compact mode to keep output stable and single-line.
    cmd = [sys.executable, "-m", "tools.cli", "--compact"]
    if replay:
        cmd.append("--replay")
    cmd.append(question_text)

    r = subprocess.run(cmd, capture_output=True, text=True)
    # CLI contract in this repo prints a single line to stdout on success.
    # On failure, it may print traceback; we capture all.
    stdout = (r.stdout or "").strip()
    stderr = (r.stderr or "").strip()

    # Normalize: always store combined output for deterministic scoring inputs
    combined = (stdout + ("\n" + stderr if stderr else "")).strip()

    # Minimal shape expected by scorer.
    return {
        "status": "OK" if r.returncode == 0 else "FAIL",
        "returncode": r.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "combined": combined,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default="fixtures/evalset/v4/questions.jsonl")
    ap.add_argument("--out", default="artifacts/eval/v4/run_output.jsonl")
    ap.add_argument("--no-replay", action="store_true")
    args = ap.parse_args()

    qpath = Path(args.questions)
    if not qpath.exists():
        print(f"[FAIL] missing questions file: {qpath}")
        return 2

    questions = read_jsonl(qpath)
    rows: List[Dict[str, Any]] = []

    for q in questions:
        qid = q.get("qid")
        qt = q.get("question_text")
        as_of = q.get("as_of_utc")
        req = q.get("required_modes", [])
        if not isinstance(qid, str) or not isinstance(qt, str) or not isinstance(as_of, str):
            print(f"[FAIL] invalid question shape: {q}")
            return 2

        r = run_one(qt, replay=(not args.no_replay))
        rows.append({
            "qid": qid,
            "question_text": qt,
            "as_of_utc": as_of,
            "required_modes": req,
            "result": r,
        })

    write_jsonl(Path(args.out), rows)
    print(f"[OK] wrote {args.out} ({len(rows)} questions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())