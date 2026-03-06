# 🧮 Goal2 MathLock Spec V2 (Deterministic Definitions — Resolved)

Status: **LOCKED (V1)**  


> **DEPRECATED NOTE:** Annex V1 remains authoritative for definitions explicitly bound to Goal1end code (e.g., canonicalize/hash).
> Numeric constants / thresholds / tie-breakers are SSOT in `Goal2_MathLock_Spec_V2.md`.
Purpose:
- Remove all `[REFERENCE_REQUIRED]` placeholders by **binding to existing deterministic code** (ALIVE_AI Goal1end) or by **introducing a single, explicit deterministic rule** where code was silent.
- Provide **implementation-grade** definitions so Cookbook/Impl/Code can be executed with **interpretation = 0**.

Authority:
- This file is the SSOT for *math/normalization/hash/orbit/score* definitions used by Goal2.
- If any rule conflicts with higher authority (Constitution/Goal2_Spec_Locked/Goal2_Execution_Semantics_Lock), treat as **AMBIGUOUS_SPEC → ABORT**.

---

## A. Canonical Text Normalization (NORM-V1)

This is bound 1:1 to `src/phase1/alias.py:canonicalize` (Goal1end).

**Input:** any Python `str`  
**Output:** canonical `str` (not bytes)

Algorithm (exact):
1) If `text is None`: return `""`
2) `s = unicodedata.normalize("NFKC", text)`
3) `s = s.lower()`
4) Translate ASCII punctuation to spaces using the map for:
   `!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~`
5) `s = s.strip()`
6) Collapse all whitespace runs (`\s+`) to a single space `" "`

Result: `canonical_text = s`

**Notes:**
- TAB characters are treated as whitespace and are collapsed (no ABORT).
- Control/zero-width characters are not specially removed beyond what NFKC and whitespace collapsing imply.

---

## B. Hashing (HASH-V1)

**Theme Hash** and other hash-derived integers use:

- Algorithm: **SHA-256**
- Input: `canonical_text` from NORM-V1 encoded as UTF-8 bytes.
- Digest: 32 bytes.

### Integer projection (H64-V1)
Define `h64` as the **lowest 8 bytes of the digest interpreted as unsigned big-endian**:

- `digest = sha256(utf8_bytes).digest()`
- `h64 = int.from_bytes(digest[-8:], "big", signed=False)`

### Integer projection (H32-V1)
Define `h32` as `h64 & 0xFFFFFFFF`.

---

## C. Scoring Primitives

### C1) Tokenization (TOK-V1)

Bound 1:1 to `src/phase1/gating.py` behavior.

- Input: raw question `str`
- Process: `q = NORM-V1(question)`
- Tokens: split on `" "` and drop empty tokens.

Formally:
- `tokens = [t for t in q.split(" ") if t]`
- `tok_n = len(tokens)`

No language-dependent morphology is allowed in TOK-V1.

---

### C2) complexity_score(question, idf_sum) (CS-V1)

Bound 1:1 to `src/phase1/gating.py:compute_cs`.

Constants:
- `cs_max_x = 20.0`
- `tok_cap = 20`

Steps:
1) `q = NORM-V1(question)`; if empty → return `0.0`
2) `tok_n = TOK-V1(q)` length
3) `structure = min(tok_n, tok_cap) / tok_cap`  (range 0..1)
4) `x = max(0.0, float(idf_sum)) + float(structure)`
5) `cs = clamp01(x / cs_max_x)`

`clamp01(y)`:
- if `y < 0`: 0
- if `y > 1`: 1
- else `y`

#### CS-V1 policy thresholds (GATE-POLICY-V1)
Bound 1:1 to `src/phase1/gating.py:decide`:

- `cs < 0.2` → `max_loops=0`, `auto_gap=False`, `depth_boost=0`
- `0.2 <= cs <= 0.7` → `max_loops=4`, `auto_gap=True`, `depth_boost=0`
- `cs > 0.7` → `max_loops=8`, `auto_gap=True`, `depth_boost=1`

---

### C3) divergence_score / conflict weight (DS-V1)

Bound partially to `src/phase1/divergence.py` (score accumulation and deepening),
and **fully defined here** for missing `weight` semantics.

#### DS-V1 weight rule (WEIGHT-V1)
When the Conflict Judge detects a *conflicting R-type edge pair*:

- Let the conflict pair be `(e1_id, e2_id)` where `e1_id < e2_id` (lexicographic).
- Each **distinct** conflict pair contributes:
  - `weight = 0.5`

Per iteration:
- `iteration_weight = 0.5 * distinct_conflict_pairs_count`

Update:
- `divergence_score += iteration_weight`
- If `divergence_score >= 1.0` and `focus_node is None`: set `focus_node = conflict_node_id` (first trigger)

Deepening:
- If `divergence_score >= 1.0`: `max_loops += 2`
- Hard clamp: `MAX_LOOPS_HARD = 10`

---

### C4) Value of Information (VOI-V1) and epsilon

Goal2 uses VOI to decide *backtrack / termination* deterministically.

Let:
- `N_prev = number of unique node_ids in reasoning_tree before iteration`
- `E_prev = number of unique edge_ids in reasoning_tree before iteration`
- `N_new = number of newly added unique node_ids in this iteration`
- `E_new = number of newly added unique edge_ids in this iteration`

Define:
- `voi = (N_new + E_new) / (1 + N_prev + E_prev)`

Define `ΔVoI` as the current iteration `voi` (since VOI is defined per-iteration gain).

**epsilon (EPS-V1):**
- `epsilon = 0.01`

Backtrack trigger:
- If `ΔVoI < epsilon` for **2 consecutive iterations**, backtrack to parent intersection node.

---

## D. Spatial / Orbit Constants (SPACE-V1)

These constants are fixed for V1:

- `TILE_WIDTH = 16384`
- `TILE_HEIGHT = 16384`
- `Max_Orbits = 4096`
- `Orbit_Height = TILE_HEIGHT`

Global coordinate composition:
- `Global_X = Tile_ID * TILE_WIDTH + Local_X`
- `Global_Y = Tile_ID * TILE_HEIGHT + Local_Y`

### Theme Orbit (ORBIT-V1)
Given theme string `theme`:

1) `h64 = HASH-V1(theme)` (H64-V1)
2) `Slope = (h64 % Max_Orbits) + 1`   (range 1..Max_Orbits)
3) `Bias  = ((h64 >> 16) % Orbit_Height)`
4) For any x: `y = (Slope * x + Bias) mod Orbit_Height`

Overflow policy:
- Orbit calculation uses integer arithmetic and modulo only.
- Any write that violates orbit constraint must be rejected at validator stage.

Collision policy:
- If orbit-derived coordinate collides with existing coordinate, apply **linear probe** with deterministic step:
  - step = `(h32 | 1)` (odd) where `h32 = H32-V1(theme)`
  - probe k = 0..K_MAX (K_MAX=1024)
  - next = `(coord + k*step) mod Orbit_Height`
- If K_MAX exceeded → ABORT (spec violation).

---

## E. Temporal Decay / Lambda (DECAY-V1)

Decay function:
- `Score_new = Score_old * exp(-λ * Δt_seconds)`

Where:
- `Δt_seconds = max(0, t_now - t_bake)` in seconds (integer)

Lambda table (by memory partition):
- `external_claim`: `half_life_days = 30`
- `user_claim`: `half_life_days = 365`
- `ai_derived_claim`: `half_life_days = 7`
- `conversational_utterance`: `half_life_days = 2`

Convert half-life to λ:
- `λ = ln(2) / (half_life_days * 86400)`

Non-volatile skip rule:
- If claim epistemic status is `AbsoluteTruth` → decay is skipped (`Score_new = Score_old`).

---

## F. Reflex Confidence (REFLEX-V1)

Reflex bypass is allowed only when confidence is deterministic.

Define:
- `question_hash = SHA256(utf8(NORM-V1(question))).hexdigest()`
- Reflex hit exists when there is an exact stored entry with the same `question_hash`
  AND the stored `canonical_question` exactly equals `NORM-V1(question)`.

Confidence:
- If exact hit: `confidence = 1.0`
- Else: `confidence = 0.0`

Threshold:
- `confidence >= 0.99` (as per Cookbook)

Pronoun resolution window:
- Last 10 turns as per Cookbook; resolution uses NORM-V1 + exact match only (no probabilistic coref).

---

## G. MathLock Abort Conditions (MATHLOCK-ABORT-V1)

Immediate ABORT if any occurs:
1) Any symbol/constant/algorithm used by Cookbook/Impl/Code is not defined in this Annex V1.
2) NORM-V1 / TOK-V1 / HASH-V1 / CS-V1 / DS-V1 / VOI-V1 / SPACE-V1 / DECAY-V1 / REFLEX-V1 outputs mismatch golden vectors.
3) Orbit collision probe exceeds `K_MAX`.
4) Replay determinism fails (same log + same input → different output).

