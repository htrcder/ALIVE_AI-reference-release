from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[1]
BYTES_DIR = ROOT / "recorded" / "bytes"
META_DIR = ROOT / "recorded" / "meta"


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch(url: str, timeout: float = 20.0) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "ALIVE_AI/Goal3-RecordedFetch (deterministic)",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--kind", default="web")
    ap.add_argument("--note", default="")
    ap.add_argument("--timeout", type=float, default=20.0)
    args = ap.parse_args()

    b = fetch(args.url, timeout=args.timeout)
    h = _sha256(b)

    BYTES_DIR.mkdir(parents=True, exist_ok=True)
    META_DIR.mkdir(parents=True, exist_ok=True)

    out_bin = BYTES_DIR / f"{h}.bin"
    out_meta = META_DIR / f"{h}.json"

    if out_bin.exists():
        if out_bin.read_bytes() != b:
            print(f"[FAIL] hash collision mismatch for {h}")
            return 3
    else:
        out_bin.write_bytes(b)

    meta: Dict[str, Any] = {
        "sha256": h,
        "kind": args.kind,
        "url": args.url,
        "size": len(b),
        "note": args.note,
    }

    if out_meta.exists():
        old = json.loads(out_meta.read_text(encoding="utf-8"))
        if old.get("sha256") != h:
            print("[FAIL] meta sha mismatch")
            return 3
    else:
        out_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[OK] fetched+recorded sha256={h} size={len(b)} url={args.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())