# Constitution Folder Guide

**AI-generated documentation notice**
This document was generated as part of the repository's AI-assisted documentation layer. It is a navigation and clarification document, not a primary authority source.

## What this folder is

This folder contains the project's constitutional documents.
These texts define the highest-level rules, invariants, and non-negotiable constraints used to interpret the rest of the repository.

If you want to understand *why* the repository is structured this way, start here.
If you want to know *what code currently exists*, see the root-level status and runbook documents instead.

## What these files are for

The constitution documents are included in this release because this project is not only a codebase.
It is also a rule-bound architecture release built around explicit invariants such as:

- append-only truth handling
- deterministic replay and reproducibility
- separation between reasoning structure and language output
- strict handling of evidence, authority, and implementation claims

These documents preserve the original rule system that shaped the architecture direction.

## Important distinction

The constitution files are **not** the same thing as:

- currently implemented behavior in `src/`
- test-confirmed coverage in `tests/`
- extension/reference materials in `docs/20_REFERENCE/`
- ideation/source materials in `docs/00_The_Seed/`

They define the governing rule layer, not a guarantee that every downstream design idea has already been implemented.

## Why the originals are preserved in Korean

The original constitutional texts are preserved in Korean to retain the author's original wording, nuance, and intent.
They are part of the provenance of the project and are kept in their source language for archival integrity.

Non-Korean readers can still use this repository effectively by following the English navigation documents in the repository root and under `docs/`, then translating these constitutional texts as needed.

## For non-Korean readers

If you do not read Korean, use this order:

1. Read `README.md`
2. Read `00_PROJECT_STATUS.md`
3. Read `02_AUTHORITY_ORDER.md`
4. Read `03_AI_ASSISTED_DISCLOSURE.md`
5. Return to this folder and translate the constitutional texts as needed
6. Then move to `docs/02_Specifications/` and `docs/20_REFERENCE/`

This will give you enough context to understand what is authoritative, what is implemented, and what is only preserved as design/reference material.

## Practical reading note

If there is ever tension between:

- code behavior,
- extension/reference materials,
- ideation texts,
- and constitutional rules,

this folder exists to preserve the highest-level architectural intent.
Use the repository's authority-order guidance when interpreting conflicts.

## Repository role

This repository is published as a **read-only reference release**.
The constitution files are included so that future readers, researchers, and forkers can understand the original rule framework behind the project, even if they choose to implement their own variations elsewhere.
