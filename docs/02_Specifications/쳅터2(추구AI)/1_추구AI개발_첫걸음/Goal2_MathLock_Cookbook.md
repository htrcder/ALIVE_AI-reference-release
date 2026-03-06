# Goal2_MathLock_Cookbook.md

## (Deterministic Coding Execution Manual --- Research Difficulty = 0)

## Authority & Definitions Lock

- 본 Cookbook은 실행 절차를 요약한 문서이며, **정의/상수/정규화/해시 규격의 SSOT는**
  `Goal2_MathLock_Spec_V2.md` 이다.
- Cookbook/Impl/Code에서 사용되는 모든 심볼/상수/알고리즘이 Annex에 정의되어 있지 않으면
  **즉시 ABORT** (해석 금지).


This document locks Goal2 (추구AI) into fully deterministic,
implementation-only rules. No interpretation allowed. If rule conflicts
→ ABORT.

  -----------------------------------
  GLOBAL INVARIANTS (DO NOT MODIFY)
  -----------------------------------

1.  Append-only storage.
2.  Replay determinism: same log + same input → identical output.
3.  Logical Coordinate (x,y) immutable after creation.
4.  A-Channel bit integrity preserved.
5.  LLM = translator only (no reasoning authority).
6.  No silent behavior change.

  ---------------------------------
  PHASE 1.1 --- Complexity Gating
  ---------------------------------

Function: complexity_score(question) -\> float \[0,1\]

Rules: C_s \< 0.2 → max_loops=0, disable reasoner 0.2--0.6 → default
loops \>0.7 → max_loops \*= 2 (cap=8), depth+1

Gate: - For C_s\<0.2, reasoner must not be called. - Deterministic score
for identical input.

  ------------------------------------------------------
  PHASE 1.2 --- Contradiction Deepening + Backtracking
  ------------------------------------------------------

Trigger: If conflicting R-type edges exist → divergence_score += weight

If divergence_score \> 1.0: increase loops +2 focus node = conflict node

Backtrack rule: If ΔVoI \< epsilon for 2 iterations → rollback to parent
node.

Gate: - Conflicting input expands loops deterministically. - Backtrack
reduces path length.

  -------------------------------------
  PHASE 1.3 --- Logic Gap Self-Repair
  -------------------------------------

Function: logic_completeness(path, intent)

If Why-question and no CAUSE edge → L_score \< threshold

If L_score \< threshold: trigger 1 repair attempt re-bake missing node
once

If still insufficient: return "insufficient evidence"

Gate: - No artificial causality allowed. - Max 2 repair attempts.

  ------------------------------------------
  PHASE 2.1 --- Infinite Canvas + Sharding
  ------------------------------------------

Shard rule: If shard_size \> 10MB → create new shard theme\_\_sN

Global coordinate: Global_X = Tile_ID \* TILE_WIDTH + Local_X

Gate: - Cross-shard lookup must be seamless. - No data loss after shard
split.

  -----------------------------------
  PHASE 2.2 --- Theme Orbit Formula
  -----------------------------------

y = (Slope\*x + Bias) mod Height

Slope = (hash(theme) % Max_Orbits) + 1 Bias = (hash(theme) \>\> 16) %
Height

Reject writes violating orbit rule.

Gate: - Same theme → identical orbit. - Different themes → deterministic
intersection.

  -----------------------------------------------
  PHASE 2.3 --- Temporal Decay + Future Trigger
  -----------------------------------------------

Score_new = Score_old \* exp(-λ\*(t_now - t_bake))

Pending → Active flip when t_now \>= lock_time

Gate: - Time-based activation deterministic. - Decay skipped for
non-volatile data.

  ----------------------------------------
  PHASE 3.1 --- Farmer Core + IDF Census
  ----------------------------------------

Mass(word) = ln(Total_Docs / (1 + DF(word)))

Idle-time baking only. Suspend immediately when user query arrives.

Gate: - Farmer yields instantly. - Census append-only.

  ----------------------------
  PHASE 3.2 --- Reflex Layer
  ----------------------------

If question_hash hit AND confidence ≥ 0.99: bypass reasoner

Maintain last 10 turns for pronoun resolution.

Gate: - Reflex avoids reasoner call. - Deterministic resolution.

  ---------------------
  LLM TRANSLATOR LOCK
  ---------------------

LLM receives: - Logic_Map(JSON) only.

LLM forbidden: - Inventing facts. - Modifying structure.

Violation → ABORT.

  ---------------
  END CONDITION
  ---------------

If all gates pass → Goal2 mathematically locked.