import json
import hashlib
from pathlib import Path

ART = Path("artifacts")
MANIFEST = ART / "manifest.json"
MANIFEST_SHA = ART / "manifest.sha256"

HASHED_ARTIFACTS = ["junit.xml", "pytest-report.json", "coverage.xml"]
REQUIRED_FILES = HASHED_ARTIFACTS + ["manifest.json", "manifest.sha256"]

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def main() -> int:
    # 1) 필수 파일 존재
    for name in REQUIRED_FILES:
        if not (ART / name).exists():
            print(f"[FAIL] missing artifact: {name}")
            return 2

    # 2) manifest.json 로드 + 스키마 체크
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[FAIL] manifest.json parse error: {e}")
        return 3

    if not isinstance(data, dict) or "meta" not in data or "files" not in data:
        print("[FAIL] manifest schema mismatch: require {meta, files}")
        return 4

    meta = data["meta"]
    files = data["files"]

    # 3) meta 필수 키 존재 확인 (값은 환경 따라 달라도 OK)
    for k in ("git_head", "python", "platform", "timestamp_utc", "command", "seed"):
        if k not in meta or not meta[k]:
            print(f"[FAIL] manifest.meta missing: {k}")
            return 5
        if not isinstance(meta.get("seed"), str) or not meta["seed"].strip():
            print("[FAIL] manifest.meta.seed missing/empty (Constitution v3)")
            return 5

    # 4) 해시 비교 (junit/report/coverage)
    for name in HASHED_ARTIFACTS:
        expected = files.get(name)
        if not expected:
            print(f"[FAIL] manifest.files missing hash entry: {name}")
            return 6
        actual = sha256_file(ART / name)
        if actual != expected:
            print(f"[FAIL] hash mismatch: {name}")
            print(f"  expected={expected}")
            print(f"  actual  ={actual}")
            return 7

    # 5) manifest.json 자체 해시 비교 (manifest.sha256)
    expected_manifest_hash = MANIFEST_SHA.read_text(encoding="utf-8").strip()
    actual_manifest_hash = sha256_file(MANIFEST)
    if actual_manifest_hash != expected_manifest_hash:
        print("[FAIL] hash mismatch: manifest.json (via manifest.sha256)")
        print(f"  expected={expected_manifest_hash}")
        print(f"  actual  ={actual_manifest_hash}")
        return 8

    print("[OK] artifacts + manifest verified (schema + hashes)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
