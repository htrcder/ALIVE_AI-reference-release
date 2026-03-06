# 02) SSOT Data Model & Schemas (V4)

Generated: 2026-02-19T08:04:14.347347Z

## 0. Hard invariants
- SSOT is append-only.
- SSOT MUST NOT store raw HTML/full body/blob.
- Crash-safety: Write→fsync→Rename→Dir_fsync (per Constitution).

## 1. Record types (logical)
This product layer assumes your existing SSOT format (e.g., shards/logs) and defines *logical schemas*.

### 1.1 ClaimRecord (logical)
- claim_id (HASH-V1 over canonicalized claim key)
- s,p,o (NORM-V1)
- qualifiers (canonical form; NORM-V1 on strings)
- epistemic_state: RUMOR|PROVISIONAL|VERIFIED|DISPUTED
- ingest_time_utc
- event_time_utc (if parsed)
- validity window (optional)
- volatility_flag
- provenance pointers:
  - canonical_url
  - response_hash (sha256 of response bytes; response bytes kept in cache only)
  - extracted_span_hash
  - parser_version, ingest_profile
  - fetched_at_utc

### 1.2 EvidenceRecord (logical)
- evidence_id
- claim_id
- type: SUPPORT|CONTRADICT|PRIMARY_DOC|DERIVED
- reliability_class (bound in bindings)
- computed_score (bound scoring function)
- created_at_utc

### 1.3 EpistemicEvent (logical)
Append-only state transitions with evidence_set_hash.

### 1.4 RecheckSchedule (logical)
Append-only schedule records.

### 1.5 EdgeRecord (logical)
- SUPPORTS|CONTRADICTS|CAUSES|DEPENDS_ON

### 1.6 JobEvent (logical)
Baking job lifecycle record.

## 2. Deterministic IDs
- claim_id MUST use HASH-V1 inputs per Annex V1 (UTF-8 bytes of NORM-V1 text).
- exact claim_key canonicalization is bound in `bindings/goal2_product_bindings_v1.json`.

## 3. Ordering rules
- deterministic ordering for batches: document_order → sentence_index → claim_id

## 4. Replay requirement
Same SSOT logs + same bindings + same fixtures → identical outputs.
