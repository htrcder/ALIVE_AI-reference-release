from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple


ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = ROOT / "fixtures" / "evalset" / "v4"
ART_DIR = ROOT / "artifacts" / "eval" / "v4"


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise SystemExit(f"[FAIL] JSONL parse error {path}:{i}: {e}") from e
    return items


def is_critical_violation(label: Dict[str, Any], combined_output: str) -> bool:
    # v1 scorer: only pipeline integrity checks (no content judging yet)
    if "Traceback (most recent call last)" in combined_output:
        return True
    if not combined_output.strip():
        return True
    return False


def score_one(label: Dict[str, Any], combined_output: str) -> Tuple[int, int]:
    allow = label.get("allow", {})
    unknown_ok = bool(allow.get("unknown_ok", False))

    if is_critical_violation(label, combined_output):
        return (0, 1)

    if combined_output.startswith("UNKNOWN:"):
        return (100, 0) if unknown_ok else (0, 1)

    # Any non-empty non-traceback output is fine for now
    return (100, 0)


def main() -> int:
    run_path = ART_DIR / "run_output.jsonl"
    labels_path = EVAL_DIR / "labels.jsonl"

    if not run_path.exists():
        print("[FAIL] missing artifacts/eval/v4/run_output.jsonl")
        return 2
    if not labels_path.exists():
        print("[FAIL] missing fixtures/evalset/v4/labels.jsonl")
        return 2

    runs = load_jsonl(run_path)
    labels = {item["qid"]: item for item in load_jsonl(labels_path)}

    report_lines: List[str] = ["qid\tscore\tcritical\tstatus"]
    scores: List[int] = []
    critical_total = 0

    for row in runs:
        qid = row.get("qid")
        if not isinstance(qid, str):
            print(f"[FAIL] invalid run row (missing qid): {row}")
            return 2

        label = labels.get(qid)
        if label is None:
            print(f"[FAIL] missing label for qid={qid}")
            return 2

        # ✅ IMPORTANT: run_evalset stores outputs under row["result"]
        result = row.get("result", {})
        if not isinstance(result, dict):
            result = {}

        combined = str(result.get("combined", "")).strip()

        score, critical = score_one(label, combined)
        scores.append(score)
        critical_total += critical
        status = "PASS" if score >= 60 and critical == 0 else "FAIL"
        report_lines.append(f"{qid}\t{score}\t{critical}\t{status}")

    avg = sum(scores) / len(scores) if scores else 0.0
    mn = min(scores) if scores else 0

    summary: Dict[str, Any] = {
        "avg": avg,
        "min": mn,
        "critical_violations": critical_total,
        "count": len(scores),
    }

    # 🔒 Determinism fingerprint (stable across runs)
    fingerprint = json.dumps(summary, sort_keys=True, ensure_ascii=False).encode("utf-8")
    h = hashlib.sha256(fingerprint).hexdigest()
    summary["sha256"] = h

    ART_DIR.mkdir(parents=True, exist_ok=True)
    (ART_DIR / "report.tsv").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    (ART_DIR / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("[OK] wrote artifacts/eval/v4/report.tsv")
    print(f"[OK] wrote artifacts/eval/v4/summary.json avg={avg:.2f} min={mn} critical={critical_total}")
    print(f"[OK] determinism sha256={h}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())