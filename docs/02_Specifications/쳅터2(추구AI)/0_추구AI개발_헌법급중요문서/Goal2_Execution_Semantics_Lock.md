# 🔒 SSOT Write Validator (Hard Gate)

모든 SSOT write 직전 다음 검사를 수행한다.

1. 금지 필드 검사
   - raw_html
   - full_text_body
   - external_document_blob
   - unparsed_content

2. 길이 제한 검사
   - 단일 Claim payload > MAX_CLAIM_BYTES → Reject

3. HTML 패턴 검사
   - "<html", "<body", "<script" 포함 시 Reject

4. Deterministic Hash 검사
   - 동일 source + 동일 parser → 동일 Claim set 생성 여부 확인
   - 불일치 시 Abort

이 Gate를 통과하지 못하면 SSOT write 금지.

# 🌐 Global Scan Output Schema

Global View Mode 실행 시,
LLM 이전 단계에서 반드시 다음 구조를 생성한다.

{
  "scan_scope": "global",
  "clusters": [
    {
      "cluster_id": "...",
      "node_count": N,
      "intersection_count": M,
      "key_paths": [node_id1, node_id2, ...]
    }
  ],
  "top_intersections": [
    {
      "node_a": "...",
      "node_b": "...",
      "weight": W
    }
  ],
  "confidence_summary": {
      "fact_ratio": x,
      "rumor_ratio": y,
      "uncertain_ratio": z
  }
}

LLM에는 위 JSON만 전달 가능.
LLM은 이 구조를 수정할 수 없다.



# Goal2 (추구AI) Execution Semantics Lock

This document extends the existing Spec-Locked layer
and fixes execution order, priority hierarchy,
conflict resolution, and deterministic policy rules.

Reference base:
- Goal2_Full_Function_List_215_Merged.md
- Goal2_Spec_Locked.md

This file eliminates remaining functional ambiguity.

---

# 1. Global Layer Hierarchy (Hard Priority Order)

L6 Policy Layer        (highest authority)
L5 Reasoning Layer
L4 PNG / Spatial Layer
L3 Baking / Storage Layer
L2 Exploration Layer
L1 Input Layer         (lowest authority)

Rule:
Higher layer may constrain lower layer.
Lower layer may NOT override higher layer.

Conflict Resolution:
If two layers conflict → higher layer wins deterministically.

---

# 2. Deterministic Execution Order (Per Query)

Step 1: Input Classification (L1)
Step 2: Mode Selection (Knowledge / Conversation)
Step 3: Exploration (L2)
Step 4: Baking (if new knowledge)
Step 5: Spatial Mapping (L4 traversal)
Step 6: Reasoning Construction (L5)
Step 7: Policy Validation (L6)
Step 8: Output Generation

No step skipping allowed except when explicitly marked OPTIONAL.

---

# 3. Exploration Strategy Lock

Initial Depth = 1
Initial Breadth = 3

Expansion Rule:
If logical_density < 176-threshold → depth += 1
Max Depth = 7
Max Breadth per node = 5

Termination Rule:
Stop when:
- logical_density satisfied OR
- depth limit reached OR
- no new nodes discovered

---

# 4. Global Contemplation Definition

Global View = scan all nodes connected within 2-hop radius
Local View = scan only direct neighbors

Rule:
If question complexity >= 5 concepts → Global View required.
Else → Local View.

---

# 5. Automatic Linking Determinism

Link Valid if:
- >= 2 structural intersections OR
- 1 direct relation + 1 temporal overlap

Otherwise → reject link.

---

# 6. Strategy Switching Rule

Switch from analytic mode to comparative mode IF:
- ≥3 parallel reasoning trees detected

Switch to hypothesis mode IF:
- unresolved contradiction AND ≥2 supporting nodes exist

No random switching allowed.

---

# 7. Learning Definition (Non-AGI Learning)

Learning Event occurs ONLY when:
- new structural link created OR
- status transition recorded OR
- hypothesis promoted to confirmed

No gradient-based modification allowed.
All changes must be append-only logged.

---

# 8. Dialogue Containment Rule

Conversation Mode:
- Cannot trigger Baking.
- Cannot alter structural links.
- Can reference baked knowledge only.

Knowledge Mode:
- May trigger baking if pattern matches claim grammar.

---

# 9. Deterministic Output Rule

Given identical:
- artifacts/goal1/slots_goal1.log
- artifacts/goal1/turns_goal1.log (dialogue flow only; not knowledge SSOT)
- query
- execution limits

Reasoning tree MUST be identical.

If non-identical → system considered invalid.

---

# 10. Resource Guardrails

Max Node Scan per query = 500
Max Reasoning Trees = 5
Max Hypotheses per query = 3

Exceeding limit → deterministic truncation (lowest confidence first).

---

# Completion Statement

With this Execution Semantics Lock added,
functional equivalence of 추구AI becomes
theoretically enforceable, provided full implementation
of 215 functions + Spec-Locked + this file.

