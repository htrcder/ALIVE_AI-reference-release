# docs/20_REFERENCE — Reference / Extension Materials (May Be Unimplemented)

**AI-generated documentation notice**  
This file was written by an AI as part of an AI-assisted publication workflow. It clarifies how to interpret the materials under `docs/20_REFERENCE/`.

## What this folder is

`docs/20_REFERENCE/` preserves **extension documents** and **working materials** that informed or proposed future expansions, including:

- **강화의 걸음** — enhancement path documents (quality, autonomy, gates)
- **운영성능의 발전** — operations/performance evolution documents (runtime/ops ideas)
- **발생될문제해결** — problem/solution references and risk notes
- **정리안된자료** — unstructured texts, prompts, implementation notes

These materials are included to help future readers *reuse or continue* the direction.

## What this folder is NOT

This folder is **not** the authority source of truth for “what the system must do”.

- Some documents are aspirational.
- Some are exploratory.
- Some are prompt collections or execution guides.
- Some may conflict with locked documents.

If you need authoritative rules, use:
- `docs/01_Constitution/`
- `docs/02_Specifications/`
- `02_AUTHORITY_ORDER.md`

## Implementation disclaimer (important)

Many ideas in this folder are intended to be “eventually supported” but are **not guaranteed to be implemented** in this reference release.

To determine what exists in code:
- check `src/`, `tests/`, and
- `00_PROJECT_STATUS.md`.

## How a reader should use these materials

- If you are forking the project, these documents can be treated as a **backlog of design intents**.
- If you are only studying architecture, they provide context on why certain constraints exist.
- If you are implementing missing features, cross-check with:
  - Goal2 locked docs (MathLock, Execution Semantics),
  - and the mapping/gap lists under `docs/10_SPEC_MAP/`.

## Notes for non-Korean readers

The majority of materials here are Korean. Translation is expected.  
If you want the shortest path to understanding, start from:

- root `README.md`
- `00_PROJECT_STATUS.md`
- `02_AUTHORITY_ORDER.md`

and only come here once you have the conceptual map.

## “Shock-but-true” publication intent

This repository is intentionally published as a **read-only reference release** (no ongoing maintenance).  
The value is in the preserved architecture direction and artifacts—not in a promise of continued development here.
