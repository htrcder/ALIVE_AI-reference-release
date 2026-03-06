# 추구AI미 요구사항 매핑 (Reference Map)

**AI-generated documentation notice**  
This document and the current public reference-release folder structure were prepared through an AI-assisted workflow based on the author's direction. See `03_AI_ASSISTED_DISCLOSURE.md` for roles, scope, and limitations.

This file is a **navigation/mapping document** that links the author's concept text (`추구AI미.txt`) to materials included in this reference release.

> This is not a proof of implementation. It is a traceability map.

## 1. Mapping approach
We map concept requirements into three buckets:
- **A. Authority / lock specs** (`docs/02_Specifications/`, constitutions, phase specs)
- **B. Implemented code areas** (`src/`, `tests/`, `tools/`)
- **C. Extension/reference design materials** (`docs/20_REFERENCE/`)

## 2. Core concept themes and where they appear

### 2.1 Append-only SSOT / deterministic replay
- Authority basis: constitutions + Goal/phase specs under `docs/01_Constitution/` and `docs/02_Specifications/`
- Code basis: Goal1/phase modules and replay/storage-related code in `src/goal1`, `src/phase2`, `src/phase8`, etc.

### 2.2 LLM as interface / translator-only orientation
- Authority basis: Goal2 lock documents and related phase specs (`docs/02_Specifications/`, `docs/02_Specifications/`)
- Code basis: phase3/phase8/goal2LLM-related modules (implementation maturity may vary)

### 2.3 Orbit/function-oriented semantic navigation (concept-critical)
- Strong references: `docs/20_REFERENCE/정리안된자료/` (including 작업페이즈, 논리구현, GPT논리프롬프트들)
- Related authority-space concepts: Goal2 spatial/semantic/reasoning function lists under `docs/02_Specifications//`
- Implementation claim: **must be verified case-by-case** (see `구현갭_목록.md`)

### 2.4 Infinite semantic canvas / global coordinate / sharding
- Strong references: phase text references in `docs/20_REFERENCE/정리안된자료/` and `docs/02_Specifications/`
- Related implemented areas: `src/phase2/` shard/tile/routing/index modules
- Implementation claim: verify semantic parity (design may exceed current code)

### 2.5 Intersection inference / structure-based reasoning
- Authority-space references: Goal2 reasoning function lists and execution semantics in `docs/02_Specifications/`
- Strong extension references: `docs/20_REFERENCE/정리안된자료/` (작업페이즈/GPT논리프롬프트/논리구현)
- Related code areas: `src/phase4/` reasoner/intersection_engine/cost_engine
- Implementation claim: verify exact orbit-intersection semantics before claiming parity

### 2.6 Farmer/runtime autonomy and operating performance evolution
- Reference docs: `docs/20_REFERENCE/...강화의걸음`, `docs/20_REFERENCE/...운영성능의발전`
- Related code areas: `src/runtime`, `src/phase7`, `src/goal2/runtime`, selected Goal2 engine/index/runtime modules
- Implementation claim: mixed maturity; treat as partially implemented unless verified

## 3. How to use this map
If you are trying to continue development:
1. Read authority docs first (docs/01_Constitution/, docs/02_Specifications/)
2. Inspect actual code/tests
3. Use reference docs for missing or extended semantics
4. Document gaps explicitly instead of assuming parity

## 4. Non-goal of this file
This file does not decide truth in spec conflicts. Use `02_AUTHORITY_ORDER.md` and the authority docs for conflict handling.
