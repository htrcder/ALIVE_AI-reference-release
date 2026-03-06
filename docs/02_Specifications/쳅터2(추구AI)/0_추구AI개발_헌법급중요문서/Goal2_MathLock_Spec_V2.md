# 🧮 Goal2 MathLock Spec V2 (Deterministic Constants & Tie-breakers) — LOCKED

Status: **LOCKED (V2)**  
Scope: This file is the **single source of truth (SSOT)** for all **numeric constants, scoring functions, thresholds, and tie-breakers**
used by Goal2 (추구AI).  
Non-goals: This file does **not** change Goal1 SSOT, append-only rules, or any Phase1–8 invariants.

## Authority Order
1) Constitution (제1~3)  
2) Phase1–8 + 확장 기술명세서 (including “Strict JSON / LLM 격리”, SSOT rules)  
3) Goal1end implementation (ALIVE_AI_goal1end) — where explicitly bound  
4) Goal2 spec locks / Addenda  
5) This MathLock Spec (V2)

If a conflict is discovered that cannot be resolved by the above order: **AMBIGUOUS_SPEC → ABORT**.

---

## 0) Global Determinism Rules
- All floating-point outputs MUST be **rounded to 6 decimals** at each function boundary.
- All timestamps MUST be converted to **UTC seconds** then to **day index** using `floor(delta_seconds / 86400)`.
- All sort operations MUST use the Tie-break rules in §8.

---

## 1) Canonical Text Normalization
Bound 1:1 to `src/phase1/alias.py:canonicalize` in Goal1end.  
(If you already ship `Goal2_MathLock_Annex_V1.md`, it remains valid for normalization and hashing, but V2 is SSOT for constants.)

---

## 2) Evidence Model (Minimal)
Evidence fields (required for scoring):
- `claim_key: str`
- `supports: +1 | -1`  (support / contradict)
- `source_tier: "A"|"B"|"C"|"D"`
- `evidence_type: "primary"|"secondary"|"statement"|"aggregation"`
- `published_at: int|None`  (unix seconds; None allowed)
- `retrieval_at: int`       (unix seconds; required)
- `source_url: str`
- `source_id: str`          (canonical domain/org key; used by bindings)

Independent source rule:
- Two evidences are **independent** iff `source_id` differs.

---

## 3) Source Reliability (Tier Weights)
### 3.1 Tier Base Weight
- `W_tier(A)=1.000000`
- `W_tier(B)=0.800000`
- `W_tier(C)=0.500000`
- `W_tier(D)=0.200000`

### 3.2 Evidence Type Multiplier
- `M_type(primary)=1.000000`
- `M_type(secondary)=0.700000`
- `M_type(statement)=0.500000`
- `M_type(aggregation)=0.800000`

---

## 4) Time Decay (RecencyWeight)
Define:
- `days_old = floor((as_of - published_at)/86400)`  
- If `published_at is None`: set `days_old = 3650` (10 years penalty)

Constant:
- `TAU_DAYS = 180`

Function:
- `time_decay = round6(exp(-days_old / TAU_DAYS))`
- `round6(x) = round(x, 6)`

---

## 5) Claim Score and Promotion Verdict
### 5.1 Score per Evidence
For each evidence `e` at `as_of`:
- `score_e = round6(W_tier(e.tier) * M_type(e.type) * time_decay(days_old)) * e.supports`

### 5.2 Aggregate Scores
- `S_plus = Σ score_e where supports=+1`
- `S_minus = Σ abs(score_e) where supports=-1`
- `S_net = round6(S_plus - S_minus)`

### 5.3 Active Conflict
`active_conflict = (S_plus >= 0.750000) AND (S_minus >= 0.750000)`

### 5.4 Thresholds
Constants:
- `T_verified     = 1.250000`
- `T_provisional  = 0.750000`
- `MIN_SRC_VERIFIED = 2`
- `MIN_SRC_PROVISIONAL = 1`

Verdict:
- If `active_conflict`: **DISPUTED**
- Else if `(S_net >= T_verified) AND (independent_sources_plus >= MIN_SRC_VERIFIED)`: **VERIFIED**
- Else if `(S_net >= T_provisional) AND (independent_sources_plus >= MIN_SRC_PROVISIONAL)`: **PROVISIONAL**
- Else: **RUMOR**

Note:
- `independent_sources_plus` counts distinct `source_id` among supports=+1 only.

---

## 6) Self-Question (Gap) Priority and Loop Limits
### 6.1 Gap Score
Each candidate gap/question is scored:
`GapScore = round6( (Impact * Uncertainty * Reusability) / max(Cost, 0.050000) )`

All components are in `[0,1]`:
- `Impact`: expected answer-quality gain if resolved
- `Uncertainty`: current uncertainty; default = `1 - Confidence` (see §6.3)
- `Reusability`: generality; 1=highly reusable
- `Cost`: estimated cost; minimum clamp 0.05

### 6.2 Question Selection
- `K_SELF_QUESTIONS = 5` (top-K by GapScore)
- Duplicate elimination: if `canonicalize(q1)==canonicalize(q2)`, keep the higher GapScore; tie-break by §8.

### 6.3 Confidence from Score
`Confidence = round6( abs(S_net) / (abs(S_net) + 1.000000) )`

### 6.4 Loop Budget by Complexity
Let `C_s` be complexity score in `[0,1]`.

Constants:
- `C0=0.200000`, `C1=0.600000`, `C2=0.700000`
- `LOOPS_LOW=0`, `LOOPS_MID=2`, `LOOPS_HIGH=4`, `LOOPS_MAX=6`
- `LOOPS_CAP=8`

Rules:
- If `C_s < C0`: `max_loops = LOOPS_LOW` and **reasoner MUST NOT be called**
- Else if `C0 <= C_s < C1`: `max_loops = LOOPS_MID`
- Else if `C1 <= C_s < C2`: `max_loops = LOOPS_HIGH`
- Else: `max_loops = LOOPS_MAX`
- Final: `max_loops = min(max_loops, LOOPS_CAP)`

---

## 7) Convergence / Stop Conditions
Constants:
- `EPS_GAIN = 0.010000`
- `M_STABLE = 2`
- `C_TARGET = 0.850000`

Evidence gain per iteration:
- `gain_i = abs(S_net_i) - abs(S_net_{i-1})`
- `stable` if `gain_i < EPS_GAIN`

Stop when ANY holds:
1) `stable` for `M_STABLE` consecutive iterations  
2) `loops >= max_loops`  
3) `Confidence >= C_TARGET`  
4) hard timeout / budget depletion (implementation-specific)  

---

## 8) Tie-breakers (Global)
Whenever selecting one item among equals, sort by:
1) higher primary score (e.g., GapScore, S_net, etc.)  
2) higher `independent_sources_plus`  
3) newer `published_at` (None treated as oldest)  
4) lexicographic `source_url`  
5) lexicographic `claim_key`  
6) stable fallback: lexicographic of the full JSON canonical string (NFKC, no whitespace)

This MUST be applied to:
- evidence ranking
- source selection
- gap/question selection
- cache candidate selection

---

## 9) Citation Policy (Answer Text Safety)
Goal2 may store **system-generated answer text** as payload, but MUST NOT store external raw bodies/blobs.
For quoting:
- `MAX_CONTIGUOUS_QUOTE_CHARS = 200`
- `MAX_TOTAL_QUOTE_CHARS_PER_ANSWER = 600`
- Any quote MUST be accompanied by `source_url` and `published_at` when available.
- If a quote would exceed limits → summarize into claim text (no verbatim).

---

## 10) Cache Key & Time Buckets (Speed Layer)
Constants:
- `TIME_BUCKET_HOURS = 6`
- `CACHE_TTL_HOURS = 24`
- `POLICY_VERSION = "mathlock_v2"`

CacheKey:
`CacheKey = sha256( canonical_question + "|" + scope + "|" + bucket_start_iso + "|" + POLICY_VERSION + "|" + bindings_hash )`

Bucket start:
- `bucket_start = floor(now_utc_seconds / (TIME_BUCKET_HOURS*3600)) * (TIME_BUCKET_HOURS*3600)`
- `bucket_start_iso` is ISO8601 UTC.

Invalidation:
- If any SSOT append modifies any ClaimKey referenced by the cached answer → invalidate.

---
