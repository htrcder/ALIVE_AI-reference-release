import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ARTIFACTS = Path("artifacts")
MANIFEST = ARTIFACTS / "manifest.json"
MANIFEST_SHA = ARTIFACTS / "manifest.sha256"

EXCLUDE = {"manifest.json", "manifest.sha256"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head() -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL)
        return out.decode("utf-8").strip()
    except Exception:
        return "UNKNOWN"


def _env_snapshot() -> dict[str, str]:
    """
    결정론에 영향을 줄 수 있는 env 토글은 여기서만 allowlist로 기록한다.
    (기록되지 않은 env에 의한 silent change를 줄이기 위함)
    """
    keys = [
        "ALIVE_SEED",
        "ALIVE_IN_PYTEST",
        "ALIVE_GATE_TIMEOUT_SEC",
    ]
    snap: dict[str, str] = {}
    for k in keys:
        v = os.environ.get(k)
        if v is not None:
            snap[k] = str(v)
    return snap


def main() -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)

    files: dict[str, str] = {}
    for file in ARTIFACTS.glob("*"):
        if not file.is_file():
            continue
        if file.name in EXCLUDE:
            continue
        files[file.name] = sha256_file(file)

    seed = os.environ.get("ALIVE_SEED", "").strip()

    meta = {
        "git_head": git_head(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cwd": str(Path.cwd()),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": "python tools/test_ci.py",
        "seed": seed,
        "env": _env_snapshot(),
    }

    payload = {"meta": meta, "files": files}

    MANIFEST.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    MANIFEST_SHA.write_text(sha256_file(MANIFEST) + "\n", encoding="utf-8")

    print("manifest.json generated")


if __name__ == "__main__":
    main()