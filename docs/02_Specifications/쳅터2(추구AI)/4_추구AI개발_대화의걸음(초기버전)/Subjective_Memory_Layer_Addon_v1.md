# Subjective Memory Layer Spec (Add-on for LLM v4.1)
Version: 1.0 (2026-02-20)  
Scope: **Add-on MD** to be appended under `docs/goal3_llm/` (LLM v4.1 pack).  
Goal: Allow **user-declared subjective statements** (preferences/opinions/self-reports) to be stored and recalled **without violating Constitution locks** (determinism, append-only, silent behavior change, SSOT rules).

---

## 0. Definitions
- **Objective Fact**: A claim about the external world that can be true/false independently of the user (requires evidence / SSOT-backed sources).
  - Example: “Korea GDP is X.”
- **Subjective Statement**: A user-declared internal state or opinion, authoritative **because the user declared it**.
  - Examples:
    - Preference: “I like bananas.”
    - Opinion: “I think the economy is pessimistic because …”
    - Self-report: “I felt anxious yesterday.” (Note: health-sensitive; see §8)
- **Subjective Memory Layer (SML)**: A partitioned storage & retrieval path for subjective statements that:
  - Is **append-only**
  - Is **user-scoped**
  - Is **never used as objective evidence**
  - Is **never allowed to “upgrade” to objective truth**

---

## 1. Constitution / Invariant Impact
### 1.1 Invariants touched
- Append-only: **must** be preserved (SML writes are append-only).
- Determinism: identical inputs + identical SSOT history → identical outputs.
- Silent behavior change: existing Goal2 behavior must remain unchanged unless explicitly enabled.
- SSOT hierarchy: Payload SSOT remains `.zbin`; History SSOT remains `slots.log` (or Goal2 equivalent); caches remain rebuildable.

### 1.2 Non-negotiables
- SML **cannot** change coordinate logic, shard routing, reasoner selection rules for objective answers.
- SML **cannot** be written by LLM autonomously (LLM remains translator/renderer only).
- SML **cannot** be referenced as evidence for objective claims.

---

## 2. Capability Statement
### 2.1 What SML enables
- “I like bananas.” → stored and later recalled: “You said you like bananas.”
- “I think the economy is pessimistic.” → stored and later recalled as opinion with attribution and timestamp.
- Personalization: within **Expression Channel** (LLM rendering) the system can phrase answers using remembered preferences **only when** the truth channel is already satisfied.

### 2.2 What SML does NOT enable
- It does **not** “prove” external facts.
- It does **not** auto-bake from conversation unless the user explicitly triggers an ingest/commit step.
- It does **not** allow LLM to write SSOT.

---

## 3. Data Model (Strict JSON)
This section defines **one new payload type** (or one new “claim kind”) that is compatible with Strict JSON rules.

### 3.1 SubjectiveClaim (canonical)
```json
{
  "t": "SUBJECTIVE_CLAIM",
  "v": 1,
  "user": {
    "id": "USER_LOCAL_DEFAULT"
  },
  "kind": "PREFERENCE|OPINION|SELF_REPORT",
  "topic": "string",
  "statement": "string",
  "polarity": "LIKE|DISLIKE|NEUTRAL|UNKNOWN",
  "confidence_milli": 1000,
  "time": {
    "declared_at_utc": "2026-02-20T00:00:00Z"
  },
  "source": {
    "mode": "USER_DECLARED",
    "input_ref": "conv_turn_id_or_request_id"
  }
}
```

### 3.2 Determinism constraints
- `confidence_milli` must be integer 0..1000.
- `declared_at_utc` must be taken from deterministic runtime clock policy:
  - If your kernel already has deterministic time handling: use that.
  - Otherwise: allow “declared_at_utc” to be empty and store a deterministic monotonic counter (recommended).
- No floats; no unordered maps in hashing contexts.

### 3.3 Storage routing constraints
- Subjective claims must be stored in a **separate shard/namespace**:
  - Example: `goal3_subjective.zbin` + `goal3_subjective_slots.log`
- Reason: prevent accidental mixing with objective knowledge graphs.

---

## 4. Write Policy (Explicit User Action Only)
### 4.1 “Conversation says it” is NOT enough
SML write must only occur when the user explicitly triggers a write intent, e.g.:
- CLI/API flag: `--remember` or endpoint `/remember`
- Structured command: `remember: I like bananas`
- UI toggle: “Save this as a preference”

### 4.2 Allowed writers
- Core A / kernel commit path only.
- LLM cannot write; LLM can at most propose a draft that the kernel rejects unless explicit user intent is present.

### 4.3 Forbidden writes
- Any SML write during replay.
- Any SML write during `ALIVE_IN_PYTEST` runs unless test fixture explicitly creates it deterministically.

---

## 5. Read Policy (Attribution + Non-evidence)
### 5.1 Retrieval API
Define a retrieval result as **attributed memory**, not evidence:
```json
{
  "t": "SUBJECTIVE_HIT",
  "v": 1,
  "user_id": "USER_LOCAL_DEFAULT",
  "kind": "PREFERENCE",
  "topic": "bananas",
  "statement": "I like bananas.",
  "declared_at": "…",
  "ref": {
    "slot_id": "…",
    "payload_hash": "…"
  }
}
```

### 5.2 Use in answers
- Truth Channel (A): may include a **separate section** “User said:” using SUBJECTIVE_HIT, but:
  - Must not treat it as proof for external facts.
- Expression Channel (B): may use preferences for phrasing **only when**:
  - The truth channel verdict is OK already, and
  - The preference does not introduce new objective claims.

### 5.3 Citation handling
- Subjective hits can be referenced with `[[MEM:<slot_id>]]` (distinct from `[[CIT:<claim_id>]]`).
- They must never be accepted as `[[CIT:...]]` in v4.1 boundary rules.

---

## 6. Integration with LLM v4.1 (Envelope + Renderer)
### 6.1 Extend Truth Envelope schema
Add optional field:
```json
{
  "subjective_hits": [ /* SUBJECTIVE_HIT */ ]
}
```

### 6.2 Renderer policy updates (must be deterministic)
- LLM prompt/context may include a compact list of subjective_hits, but:
  - Must be explicitly labeled as “user-declared preferences/opinions”.
  - Must include “Do not convert these into external facts.”
- Boundary checks:
  - Any line that asserts an objective fact still requires `[[CIT:...]]`.
  - Any mention of subjective memory must use `[[MEM:...]]` tagging or be purely in a “You said …” recap line.

---

## 7. Gates (New)
These are **additive gates**; existing Goal2 gates must remain unchanged.

### Gate SML-10: No Objective Contamination
- Fixture: create 1 SUBJECTIVE_CLAIM “I like bananas”.
- Query: “What fruit do I like?” → OK with memory recap.
- Query: “Are bananas healthy?” → UNKNOWN unless objective evidence exists.
- Compare: verdict + truth envelope JSON stable (deterministic).

### Gate SML-20: Explicit Write Only
- Input: “I like bananas.” without remember intent.
- Expect: SML SSOT unchanged (size/hash unchanged).
- Input: `remember: I like bananas.`
- Expect: SML SSOT appended exactly once.

### Gate SML-30: Replay LLM 0-call + No Write
- Run replay on a log containing subjective writes.
- Expect: identical reconstructed state; no additional writes; LLM invoked 0 times in replay.

### Gate SML-40: Boundary Tag Separation
- Ensure `[[MEM:...]]` cannot satisfy `[[CIT:...]]` requirements.
- Ensure renderer rejects outputs that use MEM tags to justify external facts.

### Gate SML-50: Deterministic Merge Order
- If multiple subjective hits exist, ordering must be deterministic (e.g., by `declared_at` then `slot_id`).

---

## 8. Safety / Sensitive Content Handling
Subjective statements can include sensitive data. Policy:
- By default, store only low-risk categories (preferences/opinions about non-sensitive topics).
- If statement appears to include health, sexuality, political affiliation, etc.:
  - Either refuse to store, or require explicit “consent flag” and store in a separate protected namespace.
- In all cases, retrieval must present it as “you said …” without inference.

(Implementation note: this is a policy layer; keep deterministic rules and do not infer identity traits.)

---

## 9. Implementation Checklist (Repo-Anchored, minimal)
This is an execution plan aligned with your “3 tasks at a time” workflow.

1) Add new SSOT namespace for subjective:
   - New zbin + slots log paths (no changes to existing Goal2 files).
2) Add one commit function `put_subjective_claim()`:
   - Requires explicit write intent signal.
   - Append-only write + fsync + rename + dir_fsync (Safe-Write Protocol).
3) Add retrieval function `get_subjective_hits(query, user_id)`:
   - Deterministic ordering.
4) Extend v4.1 truth envelope with `subjective_hits`.
5) Add Gate SML-10..50 tests.

---

## 10. Edge Cases (Must be deterministic)
- Conflicting preferences:
  - “I like bananas” then “I hate bananas”
  - Rule: keep both; latest wins for “current preference” view, but history remains.
- Ambiguous user id:
  - If user id is missing, use `USER_LOCAL_DEFAULT` deterministically.
- Time fields:
  - If nondeterministic wall clock is unavailable, store monotonic sequence number.
- Topic normalization:
  - Must be deterministic (lowercase, trim, collapse whitespace).
- LLM hallucination:
  - Renderer must reject if it introduces objective claims without `[[CIT:...]]`.

---

## 11. Completion Criteria
SML is considered integrated when:
- All existing Goal2 gates still PASS unchanged.
- v4.1 gates A–E still PASS.
- New SML gates SML-10..50 PASS.
- Proof artifact: updated gate mapping doc includes SML gates mapping to tests.


---
# 🔒 v2 업그레이드: 주관/객관 분리 강화 정책 추가

## FACT_STRICT_WITH_MEM_ACK 모드 (기본 활성)

1. SUBJECTIVE 정보는 [[MEM:...]] 태그로만 참조 가능.
2. OBJECTIVE 정보는 반드시 [[CIT:...]] 태그 필요.
3. SUBJECTIVE는 절대 OBJECTIVE의 근거로 사용 불가.
4. 사용자 취향은 트렌드/팩트 답변을 변경하지 않음.
5. 정치/사회 질문은 관점 나열 구조 사용.
6. 성향/정치성향 추론 금지.
7. LLM은 표현만 담당하며 SSOT write 불가.

## 추가 Gate 요구사항

- MEM이 CIT를 대체할 수 없는지 검증
- 취향이 팩트 랭킹에 영향 주지 않는지 검증
- Replay 중 subjective write 발생하지 않는지 검증
- LLM ON/OFF 시 verdict 동일성 검증

## 완료 조건

- 기존 Goal2 PASS 유지
- v4.1 Gate 유지
- 주관/객관 혼합 없음 검증 완료
