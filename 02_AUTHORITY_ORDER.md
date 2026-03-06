# Authority Order (Repository Interpretation Guide)

**AI-generated documentation notice**  
This document and the current public reference-release folder structure were prepared through an AI-assisted workflow based on the author's direction. See `03_AI_ASSISTED_DISCLOSURE.md` for roles, scope, and limitations.

This document explains how to interpret this reference release when multiple code/spec/reference files are present.

## 1. Why this file exists
This repository intentionally includes:
- implemented code
- authoritative spec/lock documents
- reference/extension documents (some not implemented)

Without an authority order, readers may over-claim implementation or resolve conflicts by guesswork.

## 2. Recommended authority order for this release
When interpreting **what the project is supposed to be**, use the following order:

1. `docs/01_Constitution/` (Constitutions)
2. `docs/02_Specifications/` (Goal2 lock docs: Goal2_Authority_Order.md, Goal2_Spec_Locked.md, Goal2_Execution_Semantics_Lock.md, Goal2_Addendum_Completeness_Lock.md, Goal2_MathLock_Spec_V2.md, Goal2_Full_Function_List_215_Merged.md, 정리문서.md)
3. `docs/02_Specifications/` (Phase0–8 + Goal1 specs and implementation details)
4. The currently included code (`src/`, `tests/`, `tools/`) for what is actually implemented
5. `docs/20_REFERENCE/` extension/reference materials (including 7 text files, 강화의 걸음, 운영성능의 발전)

## 3. Conflict handling rule
If documents conflict:
- Do **not** fill gaps by assumption
- Do **not** silently reinterpret lower-priority docs
- Mark the issue explicitly (e.g., `AMBIGUOUS_SPEC` style) and stop

## 4. Implementation claim rule
Presence of a document in this repository does **not** mean the feature is implemented.
Use `00_PROJECT_STATUS.md` and code/test inspection before making implementation claims.

## 5. Publication intent
This repository is published as a **transparent reference release** preserving:
- concept direction
- architecture rules
- implementation snapshot
- extension design materials

It is not a guarantee that all included specs were fully realized in code.
