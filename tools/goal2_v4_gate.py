from __future__ import annotations

import sys
import subprocess
import json

import hashlib
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    print(f"[OK] goal2_v4_gate scaffold (root={root})")

    eval_dir = root / "fixtures" / "evalset" / "v4"
    if not eval_dir.exists():
        print("[FAIL] missing fixtures/evalset/v4 (create in Step2)")
        return 2

    
    hashes = []
    for i in range(3):
        subprocess.check_call([sys.executable, "-m", "tools.run_evalset"])
        subprocess.check_call([sys.executable, "-m", "tools.score_evalset"])

        summary_path = root / "artifacts" / "eval" / "v4" / "summary.json"
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        h = summary.get("sha256")
        print(f"[OK] G_EVAL_20 run={i+1} sha256={h}")
        hashes.append(h)

    if len(set(hashes)) != 1:
        print(f"[FAIL] G_EVAL_20_SCORE_DETERMINISM hashes={hashes}")
        return 2
    print(f"[PASS] G_EVAL_20_SCORE_DETERMINISM sha256={hashes[0]}")

    summary_path = root / "artifacts" / "eval" / "v4" / "summary.json"
    prof_path = root / "fixtures" / "evalset" / "v4" / "scoring_profile.json"

    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    prof = json.loads(prof_path.read_text(encoding="utf-8"))
    policy = prof.get("pass", {})

    avg_min = float(policy.get("avg_min", 85))
    min_min = float(policy.get("min_min", 60))
    max_crit = int(policy.get("max_critical_violations", 0))

    avg = float(summary.get("avg", 0))
    mn = float(summary.get("min", 0))
    crit = int(summary.get("critical_violations", 0))

    if avg < avg_min or mn < min_min or crit > max_crit:
        print(f"[FAIL] G_EVAL_30_THRESHOLD avg={avg:.2f} min={mn} critical={crit}")
        return 2
    print(f"[PASS] G_EVAL_30_THRESHOLD avg={avg:.2f} min={mn} critical={crit}")

    # Step3 smoke: record_bytes tool must run (after eval PASS)
    probe = root / "fixtures" / "evalset" / "v4" / "scoring_profile.json"
    subprocess.check_call([sys.executable, "-m", "tools.record_bytes", "--src", str(probe), "--kind", "json", "--note", "gate-smoke"])
    print("[OK] record_bytes smoke")

    web_sources = root / "fixtures" / "evalset" / "v4" / "web_sources.json"
    data = json.loads(web_sources.read_text(encoding="utf-8"))
    source = data["stable_sources"][0]
    url = source["url"]

    subprocess.check_call([sys.executable, "-m", "tools.web_fetch_recorded", "--url", url, "--kind", "web", "--note", "gate-smoke"])
    print("[OK] web_fetch_recorded smoke")

    expected = source["expected_sha256"]
    recorded_bin = root / "recorded" / "bytes" / f"{expected}.bin"

    if not recorded_bin.exists():
        print(f"[FAIL] G_REALITY_10 missing recorded bytes for expected sha={expected}")
        return 2

    actual = hashlib.sha256(recorded_bin.read_bytes()).hexdigest()
    if actual != expected:
        print(f"[FAIL] G_REALITY_10 sha mismatch expected={expected} actual={actual}")
        return 2

    print(f"[PASS] G_REALITY_10_WEB_REALITY_LOCK sha256={expected}")

    pdf_sources = root / "fixtures" / "evalset" / "v4" / "pdf_sources.json"
    pdata = json.loads(pdf_sources.read_text(encoding="utf-8"))
    psource = pdata["stable_sources"][0]

    pdf_path = root / psource["path"]
    expected_pdf = psource["expected_sha256"]

    if not pdf_path.exists():
        print(f"[FAIL] G_REALITY_20 missing pdf file: {pdf_path}")
        return 2

    # record bytes (same protocol: recorded/bytes/<sha>.bin)
    subprocess.check_call([sys.executable, "-m", "tools.record_bytes", "--src", str(pdf_path), "--kind", "pdf", "--note", "gate-smoke-pdf"])

    recorded_bin = root / "recorded" / "bytes" / f"{expected_pdf}.bin"
    if not recorded_bin.exists():
        print(f"[FAIL] G_REALITY_20 missing recorded bytes for expected sha={expected_pdf}")
        return 2

    actual_pdf = hashlib.sha256(recorded_bin.read_bytes()).hexdigest()
    if actual_pdf != expected_pdf:
        print(f"[FAIL] G_REALITY_20 pdf sha mismatch expected={expected_pdf} actual={actual_pdf}")
        return 2

    print(f"[PASS] G_REALITY_20_PDF_REALITY_LOCK sha256={expected_pdf}")

    print("[PASS] goal2_v4_gate scaffold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())