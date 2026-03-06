import json
from pathlib import Path

from src.goal1.hashutil import sha256_hex
from src.goal1.safe_append import safe_append_line
from src.goal1.constants import SLOTS_PATH, META_SUMMARY_KEY
from src.runtime.llm_client import validate_exportv5



def ingest_export(export: dict, *, slots_path: Path = SLOTS_PATH) -> str:
    validate_exportv5(export)

    export_str = str(export)
    h = sha256_hex(export_str)

    safe_append_line(slots_path, f"PUT\texport_hash\t{h}")

    summary_obj = {
        "node_count": len(export["nodes"]),
        "edge_count": len(export["edges"]),
    }
    summary_json = json.dumps(summary_obj, sort_keys=True, separators=(",", ":"))
    summary_hash = sha256_hex(summary_json)

    safe_append_line(slots_path, f"PUT\t{META_SUMMARY_KEY}\t{summary_hash}")
    return h
