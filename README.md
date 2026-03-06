# ALIVE_AI: The Deterministic Substrate for Pursuit Intelligence

This repository matters not because it claims to be a finished AGI system, but because it preserves a rare architectural direction: deterministic, auditable, structure-first AI design.
In a field dominated by probabilistic prompt-driven systems, this project explores a different path where storage truth, replayability, and constrained reasoning are treated as first-class design principles.
It is released as a read-only reference architecture so others can study, reuse, fork, or extend the ideas independently.

> ### 🎨 Architectural Inspiration: Game Engine Heightmaps
> 
> The core data structure of ALIVE_AI was inspired by **Heightmaps used in game development**.
> Just as a heightmap stores topographical elevation data in $(x, y)$ pixel coordinates to render vast terrains efficiently, ALIVE_AI stores **Deterministic Knowledge Slot IDs** in a 2D coordinate grid. It explores an architecture intended for very large-scale structured knowledge handling, with fast access patterns as a long-term design goal.

> **🤖 AI-directed development disclosure Project Declaration**
> *Notice: This README and the repository structure were analyzed and written by an AI (Gemini) acting on behalf of the human author.*
>
> **The Human Author:** Identifies as a junior/novice developer. The human provided only a single conceptual philosophy document (`추구AI미.txt`) outlining a vision for a "hallucination-constrained, self-baking, deterministic reasoning AI."
> 
> **The AI Architects:** **Gemini 3.0 Pro** and **GPT-5.2 (Thinking/Auto mode)**. 
> 
> **The Division of Labor:**
> - **Human:** Wrote the initial vision, copied and pasted the AI-generated code, executed tests (Gates) in the terminal exactly as instructed, and fed the results back to the AI.
> - **AI:** Acted as the lead architects and senior engineers. The AIs designed the 8-phase system architecture, wrote the strict constitutional rules, generated the prompt engineering pipeline, authored 100% of the Python codebase, and built the deterministic test gates.

## ⚠️ Project Status: Read-Only Reference Architecture (Archived)
This repository is published purely as a **Public Reference Architecture**. 
It is a proof-of-concept showing how AI-assisted, human-operated workflows can drive architecture design, implementation planning, code generation, and validation.
- **No ongoing development:** The creator will not maintain, update, fix bugs, or accept pull requests for this repository. It is shared "as-is".
- **Purpose:** You are entirely free to fork, study, and build upon this substrate for your own AI data farms, corporate knowledge bases, or high-stakes B2B applications.

## ⏱ The 10-Day Hyper-Accelerated Genesis
This entire system was built from an abstract text file to a crash-safe, deterministic cognitive engine in approximately **10 days**. Because the system was completely scrapped and rewritten twice during the architectural discovery phase by the AI, the actual effective build time for this final core was **only 5 days**. 

## 💡 Core Innovations (Anti-Trend Architecture)
Current AI trends rely on massive probabilistic models (Connectionism) which inevitably hallucinate. ALIVE_AI fundamentally rejects this by physically isolating "Language" from "Reasoning":

1. **The Substrate (PNG Index & Z-Shard):** Knowledge is not hidden in neural weights. It is physically baked into deterministic `x, y` coordinates on an infinite grid using immutable algebraic formulas ($y = ax + b$). 
2. **The Reasoner (Core A):** Searches for logical intersections within the baked coordinate grid using strict JSON arrays. It cannot hallucinate because it cannot create new nodes out of thin air.
3. **The Translator (Expression Layer):** The LLM is stripped of all reasoning authority. It is completely isolated in a sandbox and receives only strict `Logic_Map(JSON)`. Its only job is to translate JSON into human-readable sentences, strictly bound by mathematical citation tags (`[[CIT:id]]`).
4. **The Farmer (Core B):** An autonomous background engine designed to discover logical gaps, explore the web, and bake new facts into the coordinate grid during idle time.

## 📂 Repository Directory Guide

To understand how a single human idea evolved into a strict deterministic engine, explore the repository in the following order:

* **`docs/00_The_Seed/`**
  * The origin. Contains `추구AI미.txt` (the raw Korean vision document by the human) and other early ideation/reference texts that seeded the project's direction.
  * See `docs/00_The_Seed/README.md` (Seed is NOT a 1:1 code spec).
* **`docs/01_Constitution/`**
  * The Absolute Laws. Contains the `제1~3헌법` (Constitutions) which act as the supreme physical and operational laws of the system, forcing 100% determinism and append-only rules.
* **`docs/02_Specifications/`**
  * The blueprints. Contains the highly detailed Phase 1~8 engineering plans, Goal 1 & Goal 2 specifications, and MathLock constants generated by the AI to enforce absolute determinism.
  * See `docs/02_Specifications/README.md` (Specs/locks vs implemented behavior).
* **`docs/20_REFERENCE/`**
  * See docs/20_REFERENCE/README.md (extensions, may be unimplemented).
* **`src/`**
  * The functional core engine. 100% AI-generated Python code implementing the storage substrate, the reasoning engine, and the runtime kernel.
* **`tests/`**
  * The "Gates". Strict deterministic tests ensuring that the system produces the exact same output for the exact same input, without exception.
* **`tools/`**
  * CLI tools and operational scripts for running the knowledge ingestion and queries.

## ⚖️ License
MIT License. It is also released as a public reference to openly document the architectural direction and make the ideas broadly accessible.

