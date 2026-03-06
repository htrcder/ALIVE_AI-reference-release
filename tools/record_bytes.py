from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[1]
BYTES_DIR = ROOT / "recorded" / "bytes"
META_DIR = ROOT / "recorded" / "meta"


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="path to source file to record")
    ap.add_argument("--kind", default="file", help="kind label (file/web/pdf)")
    ap.add_argument("--note", default="", help="optional note")
    args = ap.parse_args()

    src = Path(args.src)
    if not src.exists():
        print(f"[FAIL] missing src: {src}")
        return 2

    b = src.read_bytes()
    h = _sha256(b)

    BYTES_DIR.mkdir(parents=True, exist_ok=True)
    META_DIR.mkdir(parents=True, exist_ok=True)

    out_bin = BYTES_DIR / f"{h}.bin"
    out_meta = META_DIR / f"{h}.json"

    # Deterministic: write only if absent, and verify if present
    if out_bin.exists():
        if out_bin.read_bytes() != b:
            print(f"[FAIL] hash collision mismatch for {h}")
            return 3
    else:
        out_bin.write_bytes(b)

    meta: Dict[str, Any] = {
        "sha256": h,
        "kind": args.kind,
        "src_path": str(src.as_posix()),
        "size": len(b),
        "note": args.note,
    }

    if out_meta.exists():
        # keep first-write, but ensure sha256 matches
        old = json.loads(out_meta.read_text(encoding="utf-8"))
        if old.get("sha256") != h:
            print("[FAIL] meta sha mismatch")
            return 3
    else:
        out_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[OK] recorded sha256={h} size={len(b)} -> recorded/bytes/{h}.bin")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())