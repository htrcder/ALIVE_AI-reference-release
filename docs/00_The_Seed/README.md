# docs/00_The_Seed — Concept Seed & Provenance (Not a 1:1 Code Spec)

**AI-generated documentation notice**  
This file was written by an AI as part of an AI-assisted publication workflow. It documents repository intent and structure; it does **not** claim that every idea here is implemented in code.

## What this folder is

`docs/00_The_Seed/` preserves the *origin materials* used to seed the project direction:

- the human-authored concept source (`추구AI미.txt`)
- early notes / ideation materials that shaped requirements and mental models

Think of this folder as **provenance + intent**, not as an API contract.

## What this folder is NOT

This folder is **not** a one-to-one implementation specification.

- Some texts here describe *goals, metaphors, and envisioned mechanisms*.
- The implemented behavior is determined by the **code + tests + gates**, and summarized in `00_PROJECT_STATUS.md`.

If you are looking for “what is actually authoritative or locked”, start with:

- `docs/01_Constitution/` (Constitutions / invariants)
- `docs/02_Specifications/` (Phase specs, Goal specs, and locks)
- `02_AUTHORITY_ORDER.md` (how to resolve conflicts)

## How to use this folder (recommended workflow)

1) Read `02_AUTHORITY_ORDER.md` first (conflict handling / authority order).  
2) Use this folder to understand *why* certain rules exist (design intent).  
3) Confirm any claim by checking:
   - `src/` (implementation),
   - `tests/` (gates),
   - and `00_PROJECT_STATUS.md` (implemented vs not implemented).

## “Shock-but-true” rule (project philosophy)

One of the core ideas of this project is that **explanations are not proof**.  
Per the constitutions, text logs and narratives are treated as *non-evidence*; only reproducible results and verifiable artifacts count.

That philosophy is why this repository separates:
- concept texts (here),
- authority/lock documents (`docs/01_Constitution/`, `docs/02_Specifications/`),
- and executable proofs (`tests/`, gates, reproducibility docs).

## Notes for non-Korean readers

Many seed materials are Korean. Machine translation is usually sufficient to grasp intent.  
If you want a quick English entry point, start with the root `README.md` and the documents:

- `00_PROJECT_STATUS.md`
- `01_HOW_TO_RUN.md`
- `02_AUTHORITY_ORDER.md`
- `03_AI_ASSISTED_DISCLOSURE.md`
