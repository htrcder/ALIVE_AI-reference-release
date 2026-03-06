# docs/02_Specifications — Specifications, Locks, and Engineering Plans

**AI-generated documentation notice**  
This file was written by an AI as part of an AI-assisted publication workflow. It explains how to *read* this repository’s specifications; it does **not** claim that every spec is fully implemented.

## What this folder is

`docs/02_Specifications/` contains **engineering specifications** and **lock documents** used to define:

- phase-by-phase implementation plans (Phase 0–8)
- Goal-level specs (Goal1 / Goal2)
- deterministic constants / thresholds / tie-breakers (MathLock)
- execution order and policy rules (Execution Semantics)
- “spec-locked” ambiguity eliminations

This folder is the closest thing to “blueprints” in the repository.

## Authority vs. implementation (critical)

Even if a document is detailed, its presence does **not** mean it is implemented.

Use:
- `00_PROJECT_STATUS.md` for the current implementation snapshot,
- `tests/` + gates for proof of behavior.

When specs conflict, do **not** guess—follow `02_AUTHORITY_ORDER.md`.

## Recommended reading order (for new readers)

1) `docs/01_Constitution/` — invariants and non-negotiables  
2) `docs/02_Specifications/` — locks and specs (this folder)  
3) `00_PROJECT_STATUS.md` — what is implemented in the current release  
4) `docs/10_SPEC_MAP/` — mapping from concept → spec → implementation gaps  
5) `docs/20_REFERENCE/` — extension/idea materials (may be unimplemented)

## What you’ll typically find here

Depending on the subfolders, you may see:

- **Phase 0–8 tech specs / checklists**  
  (project setup, deterministic storage, reasoner adapter, strict JSON interface, gates)

- **Goal2 “locked” docs** (examples)  
  - `Goal2_Authority_Order.md`  
  - `Goal2_Spec_Locked.md`  
  - `Goal2_Execution_Semantics_Lock.md`  
  - `Goal2_Addendum_Completeness_Lock.md`  
  - `Goal2_MathLock_Spec_V2.md`  
  - `Goal2_Full_Function_List_215_Merged.md`  
  - `정리문서.md`

If you are not sure which doc is “authoritative”, consult `02_AUTHORITY_ORDER.md`.

## Notes for non-Korean readers

Many specs are Korean. That is OK:

- Start with the English files at repo root (`README.md`, `00~03_*.md`).
- Use machine translation for detailed specs.
- Use `docs/10_SPEC_MAP/` to navigate what matters.

## “Shock-but-true” design stance

This project deliberately rejects “make it sound right” engineering.  
It treats determinism + replay + locked constants as first-class requirements, even when that is inconvenient—because the goal is a reasoning substrate you can audit, not just a chatbot that sounds plausible.
