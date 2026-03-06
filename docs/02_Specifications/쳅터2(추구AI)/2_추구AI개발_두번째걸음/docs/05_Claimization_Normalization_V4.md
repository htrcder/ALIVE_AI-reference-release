# 05) Claimization & Normalization (V4)

Generated: 2026-02-19T08:04:14.347347Z

## 0. Binding to Math SSOT
- NORM-V1, HASH-V1, CS-V1 and other math utilities are defined in Annex V1.
- Do not redefine them here.

## 1. Sentence segmentation
Rules are bound in bindings:
- delimiters
- exceptions (decimals, abbreviations list)
Gate: C_SENT.

## 2. Claim extraction (deterministic)
Bindings choose extraction mode:
- RULE_BASED_V1 (recommended)
- LOCKED_PARSER_V1 (allowed only with pinned model+version+weights)
Ambiguity policy:
- never silently coerce
- fallback to UNPARSED_SENTENCE claim (epistemic=RUMOR)
Gate: C_COERCE.

## 3. Unit/date normalization
Bindings must specify:
- unit scale mapping (K/M/B, 만/억/조, %, bp)
- accepted date formats
- relative date policy (convert using fetched_at_utc or ABORT)
Gate: C_UNITDATE.

## 4. Deterministic ordering
document order → sentence index → claim_id.
