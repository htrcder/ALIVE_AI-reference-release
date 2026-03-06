# SPLITv1
import json
import os
import zlib
from pathlib import Path
from typing import Dict, Tuple


class SplitRuleIndex:
    def __init__(self):
        self.route: Dict[Tuple[int, int], int] = {}

    def get_shard(self, x: int, y: int) -> int:
        return self.route.get((x, y), 0)

    def set_shard(self, x: int, y: int, shard_id: int):
        self.route[(x, y)] = shard_id


class SplitRulesLog:
    def __init__(self, path: Path):
        self.path = Path(path)

    def append_split(self, x: int, y: int, shard_id: int):
        record = {"t": "SPLIT", "x": x, "y": y, "to": shard_id}

        canonical = json.dumps(
            record,
            sort_keys=True,
            separators=(",", ":"),
        ).encode()

        crc = zlib.crc32(canonical) & 0xFFFFFFFF
        record["crc"] = crc

        line = json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"

        self.path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.path, "a", encoding="utf-8") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())

    def replay(self) -> SplitRuleIndex:
        idx = SplitRuleIndex()

        if not self.path.exists():
            return idx

        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                except Exception:
                    raise RuntimeError("split_rules.log corrupt")

                if record.get("t") != "SPLIT":
                    continue

                crc = record.get("crc")
                if crc is None:
                    raise RuntimeError("CRC missing")

                rec_no_crc = {
                    "t": record["t"],
                    "x": record["x"],
                    "y": record["y"],
                    "to": record["to"],
                }

                canonical = json.dumps(
                    rec_no_crc,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()

                calc = zlib.crc32(canonical) & 0xFFFFFFFF

                if calc != crc:
                    raise RuntimeError("split_rules.log corrupt")

                idx.set_shard(record["x"], record["y"], record["to"])

        return idx
