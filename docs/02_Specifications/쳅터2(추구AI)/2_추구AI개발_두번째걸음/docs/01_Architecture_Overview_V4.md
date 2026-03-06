# 01) Architecture Overview (V4)

Generated: 2026-02-19T08:04:14.347347Z

Purpose: Operational, usable "Baking Pursuit AI" product architecture.

## 0. Authority binding
- Normalization: NORM-V1 is defined in `Goal2_MathLock_Spec_V2.md` (SSOT).
- Hashing: HASH-V1 (sha256 over UTF-8(NORM-V1)) is defined in `Goal2_MathLock_Spec_V2.md`.
- Any math symbol used in product docs must be present in Annex or explicitly bound in bindings.

## 1. Components
1) Source Registry (source sets, allowlists)
2) Ingest Orchestrator (job planner)
3) Fetcher (deterministic)
4) Parser/Cleaner (deterministic)
5) Claimizer (deterministic)
6) Epistemic Engine (rumor/verification/dispute + t_recheck)
7) Baking Scheduler Runtime (queues, budgets, suspend/resume)
8) Query Engine (user interactive; preempts baking)
9) Global Structural Recognition (cluster/causal/conflict/gap maps)
10) Storage Kernel (SSOT + cache separation)
11) Product API/CLI
12) Observability/Ops

## 2. End-to-end flows
### 2.1 Baking (automatic)
SourceSet → Fetch → Parse/Clean → CanonicalText(cache) → Claimize → Append ClaimBatch(SSOT) → Epistemic Update → Schedule Recheck → (optional) Global Recognition

### 2.2 User query (interactive)
Question → Translator-only LLM (ExportV5 JSON) → Retrieve claims/edges → Adjudicate conflicts → Answer + citations + as_of timestamp

## 3. Trust boundaries
- LLM translator-only; cannot write/modify SSOT.
- External sources untrusted; only deterministic claims enter SSOT.
- Cache is disposable; SSOT is append-only.

## 4. Runtime modes
- Offline batch baking
- Online queries with preemption
- Hybrid idle-window baking

## 5. Required explicit bindings
See `bindings/goal2_product_bindings_v1.json` for:
- URL canonicalization policy
- fetch headers/timeouts/retry
- ingest profiles (cleaning rulesets)
- source reliability mapping table
- budgets (max docs/claims/fetch rates)
- PDF extraction tool/version (if enabled)
