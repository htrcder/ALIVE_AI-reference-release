# 06) Epistemic Engine + Scheduler + Global Recognition (V4)

Generated: 2026-02-19T08:04:14.347347Z

## 1. Epistemic state engine
States: RUMOR | PROVISIONAL | VERIFIED | DISPUTED.
Source reliability mapping is bound in bindings.
Scoring and thresholds:
- If already locked in existing Goal2 docs, bind exactly.
- Else bindings must define deterministic scoring constants and thresholds.
Gates: E_SRC, E_SCORE, E_RECHECK, E_ANSWER.

## 2. t_recheck scheduling
Bindings define base intervals and multipliers (volatility, conflict).
Gate: E_RECHECK.

## 3. Baking scheduler runtime
Priority: Governance > User > Baking > Maintenance.
Bindings define budgets and caps.
Suspend/resume snapshot schema is pinned and must replay identically.
Gates: R_BUDGET, R_SUSPEND, R_REPLAY.

## 4. Global structural recognition outputs
Outputs: cluster_density_map, causal_chains, conflict_map, knowledge_gap_map.
Algorithm choice and thresholds are bound in bindings; must be deterministic.
Gates: G_CLUSTER, G_CHAIN, G_CONFLICT, G_GAP.

## 5. Product E2E
End-to-end deterministic replay (same logs + same bindings + same fixtures) → identical answers + citations.
Gate: P_REPLAY_E2E.
