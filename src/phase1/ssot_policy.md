# Phase 1 SSOT Policy (router_ssot_v1)

## Hard Rules
1. TARGET_CATEGORY_RULE is fixed to `router_ssot_v1`.
2. Router decision MUST NOT depend on IDF/Mass, Cs, or any probabilistic signal.
3. Cs < 0.2:
   - Warm-up/build_graph/pruning/correction/disambiguation MUST NOT run.
   - Only cache-hit AnswerRecord with evidence may answer; otherwise return UNKNOWN.
4. stats.log is SSOT for DF/TotalDocs and MUST only be updated on DOC_COMMIT.
   - Read paths must never update stats.
5. alias is surface-form unification only and MUST NOT affect candidate selection.
