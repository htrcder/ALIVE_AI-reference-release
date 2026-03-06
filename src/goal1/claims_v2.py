from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from src.goal1.hashutil import sha256_hex
from src.goal1.replay import replay_slots
from src.goal1.safe_append import safe_append_line
from src.goal1.turns import TurnHashes, append_turn_hashes


# -----------------------------
# Goal1 Claims (V2 practical)
# -----------------------------
#
# Design constraints (Goal1):
# - No guessing, no web, no LLM.
# - Append-only log (slots_goal1.log) is the only truth.
# - Deterministic: same log + same input => same output.
#
# Storage model (tab slots log):
# - claim:<claim_id>  -> minified JSON payload (no tabs/newlines)
# - idx:<x>,<y>       -> comma-separated list of claim_ids (stable append order)
#


@dataclass(frozen=True)
class Claim:
    entity: str
    relation: str
    value: str


_KO_WS = re.compile(r"\s+")


def _norm_entity(s: str) -> str:
    s = s.strip()
    s = _KO_WS.sub(" ", s)
    return s


def _strip_topic_particle(s: str) -> str:
    s = s.strip()
    # remove trailing topic particles
    for p in ("은", "는"):
        if s.endswith(p) and len(s) > 1:
            return s[: -len(p)].strip()
    return s


def _hash_to_coord97(h: str) -> tuple[int, int]:
    # Deterministic mapping to 97x97 grid.
    # Use first 8 hex chars for x, next 8 for y.
    x = int(h[:8], 16) % 97
    y = int(h[8:16], 16) % 97
    return x, y


def parse_claim_text(text: str) -> Claim | None:
    """Parse a minimal Korean claim like '고양이는 동물이다'.

    Goal1 scope: extremely conservative parsing.
    If not confidently parsed -> return None (no guessing).
    """
    t = text.strip()
    if not t:
        return None

    # Basic patterns:
    #  - '<A>는/은 <B>이다'
    #  - '<A>는/은 <B>다'
    m = re.match(r"^(.+?)(은|는)\s*(.+?)\s*(이다|다)$", t)
    if not m:
        return None

    a = _norm_entity(m.group(1))
    b = _norm_entity(m.group(3))
    a = _strip_topic_particle(a)

    if not a or not b:
        return None

    # In Goal1 we keep relation simple and explicit.
    return Claim(entity=a, relation="is_a", value=b)


def parse_question_entity(text: str) -> str | None:
    """Parse a minimal Korean question like '고양이는?' or '고양이?'."""
    t = text.strip()
    if not t:
        return None

    if t.endswith("?"):
        t = t[:-1].strip()

    t = _strip_topic_particle(t)
    t = _norm_entity(t)

    return t or None


def _det_json(obj: dict) -> str:
    # Deterministic JSON, also ensure we don't include tabs/newlines.
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if "\t" in s or "\n" in s or "\r" in s:
        raise ValueError("invalid JSON for slots log")
    return s


def ingest_claim(text: str, *, slots_path: Path) -> str:
    """Ingest a natural-language claim into Goal1 slots log.

    Returns claim_id.
    """
    claim = parse_claim_text(text)
    if claim is None:
        raise ValueError("cannot parse claim; use pattern like 'A는 B이다'")

    ent_hash = sha256_hex(_norm_entity(claim.entity))
    x, y = _hash_to_coord97(ent_hash)

    payload = {
        "t": "GOAL1_CLAIM_V1",
        "entity": claim.entity,
        "rel": claim.relation,
        "value": claim.value,
        "head": [x, y],
    }
    payload_json = _det_json(payload)
    claim_id = sha256_hex(payload_json)

    state = replay_slots(slots_path)

    claim_key = f"claim:{claim_id}"
    idx_key = f"idx:{x},{y}"

    # Update claim payload (idempotent)
    if claim_key not in state:
        safe_append_line(slots_path, f"PUT\t{claim_key}\t{payload_json}")

    # Update index list
    cur = state.get(idx_key, "")
    ids = [p for p in cur.split(",") if p]
    if claim_id not in ids:
        ids.append(claim_id)
        safe_append_line(slots_path, f"PUT\t{idx_key}\t{','.join(ids)}")

    return claim_id


@dataclass(frozen=True)
class AskClaimsResult:
    answer_text: str
    answer_hash: str


def ask_claims(question_text: str, *, slots_path: Path, turns_path: Path) -> AskClaimsResult:
    entity = parse_question_entity(question_text)
    if entity is None:
        raise ValueError("empty question")

    ent_hash = sha256_hex(_norm_entity(entity))
    x, y = _hash_to_coord97(ent_hash)

    state = replay_slots(slots_path)
    idx_key = f"idx:{x},{y}"
    ids = [p for p in state.get(idx_key, "").split(",") if p]

    claims: list[dict] = []
    for cid in ids:
        v = state.get(f"claim:{cid}")
        if not v:
            continue
        try:
            claims.append(json.loads(v))
        except Exception:
            # ignore corrupted payload
            continue

    # Deterministic answer (tone option 2: 2~3 sentences + list)
    if not claims:
        answer_lines = [
            f"내가 저장한 근거를 보면 '{entity}'에 대한 항목은 아직 없어.",
            f"'{entity}는 …이다'처럼 한 문장으로 알려주면 저장해둘게.",
        ]
    else:
        answer_lines = [
            f"내가 저장한 근거를 보면 '{entity}'에 대해 {len(claims)}개를 저장해뒀어.",
            "아래는 저장된 후보야:",
        ]
        for i, c in enumerate(claims, start=1):
            # Keep it simple, deterministic.
            v = c.get("value", "")
            answer_lines.append(f"- {i}) {entity}는 {v}이다")

    answer_text = "\n".join(answer_lines)

    in_hash = sha256_hex(question_text)
    out_hash = sha256_hex(answer_text)
    append_turn_hashes(turns_path, TurnHashes(in_hash=in_hash, out_hash=out_hash))

    return AskClaimsResult(answer_text=answer_text, answer_hash=out_hash)
