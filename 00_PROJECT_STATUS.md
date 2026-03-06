# Project Status

Seed materials are ideation/provenance; they are not 1:1 implementation contracts. See `docs/00_The_Seed/README.md`.

**AI-generated documentation notice**  
This document and the current public reference-release folder structure were prepared through an AI-assisted workflow based on the author's direction. See `03_AI_ASSISTED_DISCLOSURE.md` for roles, scope, and limitations.

This file separates **implemented code**, **partially implemented areas**, and **spec/reference-only materials** for this reference release.

> This is a documentation status map, not a formal proof of implementation.
> Use tests/gates and your own validation for confirmation.

## 1. Implemented code present (core / test-covered areas)
The following areas are present in code and accompanied by tests/tools in this release package:

- Core repository layout (`src/`, `tests/`, `tools/`)
- Goal1 storage/ingest/ask/replay related modules (`src/goal1/`)
- Phase modules present in this snapshot: `src/phase1`, `src/phase2`, `src/phase3`, `src/phase4`, `src/phase7`, `src/phase8` (not all phases exist as separate directories)
- Goal2 modules (claim/schema/scoring/mathlock/tiebreak and related runtime/index/engine folders)
- Goal2LLM modules (subjective memory/expression-related modules present)
- Extensive test suites across phases and Goal1/Goal2/Goal2LLM

## 2. Partially implemented / mixed state (code + spec coexist)
These areas are represented across code and design docs, but should be treated as **mixed maturity** unless independently verified:

- Advanced Goal2 runtime autonomy (Farmer-style background behavior)
- Extended reasoning behaviors tied to convergence, policy switching, and full learning loops
- Some Goal2 extension/runtime modules where design docs are ahead of code maturity
- LLM expression layer variants vs strict deterministic replay modes

## 3. Spec / reference only (not guaranteed implemented here)
The following are included as reference or extension design materials and are **not guaranteed to be implemented** in this release:

- "강화의 걸음" document set (`docs/20_REFERENCE/...5_추구AI개발_강화의걸음`)
- "운영성능의 발전" document set (`docs/20_REFERENCE/...6_추구AI_최종장_운영성능의_발전`)
- "발생될문제해결" reference set
- Unstructured text references / prompt files in `docs/20_REFERENCE/정리안된자료/`

## 4. High-priority gap items (concept-critical, verify before claiming)
If you want to claim strong alignment with the author's "추구AI" concept, verify implementation status of at least these items:

- Orbit function based reasoning (theme orbit / function-based navigation)
- Infinite-canvas / global semantic coordinate seamless traversal
- Intersection inference integrated into the reasoner path logic
- Deterministic handling of extended runtime/autonomy flows under replay constraints

See `docs/10_SPEC_MAP/구현갭_목록.md` for a focused checklist.

## 5. Publication posture
This repository should be presented as:
- **Reference release**
- **Implemented code + additional design/spec documents**
- **Not a claim that all included documents are fully implemented**
