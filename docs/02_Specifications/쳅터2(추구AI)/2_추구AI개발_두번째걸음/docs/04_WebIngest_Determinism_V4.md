# 04) Web Ingest Determinism Spec (V4)

Generated: 2026-02-19T08:04:14.347347Z

This spec is *enforced* by gates in this package.

## 0. Determinism goal
Identical (source_set, fetch_window, parser_version, ingest_profile, bindings) → identical canonical_text + identical ClaimBatch.

## 1. URL canonicalization
Defined by bindings:
- `url_canonicalization_v1` object in bindings.
Gate: W_URL golden vectors.

## 2. Fetch determinism
Defined by bindings:
- fixed headers
- timeout/retry/backoff
- redirect policy
Gate: W_FETCH (replay recorded response bytes).

## 3. HTML parsing/cleaning
Defined by bindings ingest_profile:
- tag blacklist
- class/id substring blacklist
- traversal order
- paragraph boundary delimiters
Text normalization MUST apply NORM-V1 (Annex V1).

Gate: W_DOM and W_NORM.

## 4. RSS/Atom
Defined by bindings:
- entry ordering
- concat delimiter policy
Gate: W_RSS.

## 5. PDF (optional)
If enabled, bindings must pin:
- extractor tool name/version
- extraction mode
- hyphenation join rules
Gate: W_PDF.

## 6. SSOT raw leakage ban
No raw HTML/full body/blob in SSOT.
Gate: W_RAW_SSOT = 0.

