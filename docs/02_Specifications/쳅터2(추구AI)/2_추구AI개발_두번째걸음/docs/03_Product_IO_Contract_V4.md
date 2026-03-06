# 03) Product API/CLI I/O Contract (V4)

Generated: 2026-02-19T08:04:14.347347Z

## 1. Standard status codes
OK | UNKNOWN | INSUFFICIENT_EVIDENCE | INVALID_INPUT | RATE_LIMITED | FETCH_FAILED | PARSE_FAILED | CLAIMIZE_FAILED | SSOT_WRITE_FAILED | REPLAY_MISMATCH | ABORT

Silent failures are prohibited.

## 2. Query
### Input
- question_text: string (NORM-V1 applied before planning)
- as_of_utc: optional (UTC), default = now
- explain: bool
- budgets: optional overrides (must be explicitly provided; no hidden defaults)

### Output
- status_code
- answer_text
- cited_claim_ids
- epistemic_summary (counts by state)
- as_of_utc
- optional explanation_bundle (strict json ids only)

## 3. Ingest Trigger
### Input
- source_set_id
- fetch_window [start,end)
- parser_version
- ingest_profile
- dry_run

### Output
- status_code
- job_id
- fetched_count/parsed_count
- claim_added_count/updated_count
- failures (url, code)

## 4. Recheck Trigger
- by claim_id or source_set_id
- reason: USER_REQUEST|INCIDENT|VOLATILE

## 5. Determinism contract
- For deterministic mode, all parameters must be specified or versioned by bindings.
- Defaults are allowed only if they are pinned in bindings with explicit version.
