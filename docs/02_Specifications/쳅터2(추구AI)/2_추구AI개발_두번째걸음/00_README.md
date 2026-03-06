# Goal2 Product-Level Package V4 (Docs + Bindings + Fixtures + Gates)

Generated: 2026-02-19T08:04:14.347347Z

This package upgrades V3 by providing:
- Product-level docs (operational blueprint)
- Explicit binding file for previously [REFERENCE_REQUIRED] items
- Fixture folders (golden vectors) with *minimal* starter vectors
- Gate implementation scaffold (pytest) that:
  - FAILS if bindings are missing
  - FAILS if fixture outputs drift
  - Enforces "no raw *external source* content (HTML/PDF bytes/full body) in SSOT" invariants at the interface level
    - NOTE: system-generated answer/explanation text MAY be stored in zbin payload for deterministic replay (per 확장 기술명세서).

Authority:
- This pack DOES NOT override your authority chain.
- Conflicts must ABORT and be resolved by editing *bindings* or higher-authority docs.

How to use:
1) Fill bindings in `bindings/goal2_product_bindings_v1.json` (required fields).
2) Add more fixtures under `fixtures/` (recommended scale per Gate plan).
3) Run: `pytest -q` under `gates/` (or integrate into your existing gate runner).

NOTE:
- This is still not "automatic completion": it is the *full product spec + enforcement harness*.
- It makes arbitrary interpretation hard by forcing explicit bindings and golden vectors.
