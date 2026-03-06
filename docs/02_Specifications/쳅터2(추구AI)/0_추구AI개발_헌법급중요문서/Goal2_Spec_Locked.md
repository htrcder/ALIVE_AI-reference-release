# 🔒 Constitutional Boundary: Goal1 Inviolability

Goal2는 Goal1 위에 얹히는 확장 레이어이며,
다음 항목은 절대 변경·완화·재해석할 수 없다.

1. Knowledge SSOT (payload) = artifacts/goal1/zshard_goal1.zbin
History SSOT (replay index) = artifacts/goal1/slots_goal1.log
Dialogue event log = artifacts/goal1/turns_goal1.log (NOT knowledge SSOT)
   Dialogue event log = artifacts/goal1/turns_goal1.log (not SSOT for knowledge)
2. 동일 로그 + 동일 입력 → 동일 출력 (Deterministic Replay)
3. Logical Coordinate는 생성 후 절대 변경 금지
4. SSOT 외 캐시는 진실이 아님 (불일치 시 폐기)
5. 원문/HTML/외부 전문 텍스트는 SSOT에 직접 저장 금지

Goal2는 위 규칙을 침범하지 않는 범위 내에서만 동작한다.
위반 시 Abort.


# Goal2 (추구AI) Functional Specification — Spec-Locked Version

This document extends the 215-function list by adding
mini I/O specifications to ambiguity-prone functions.
Purpose: eliminate interpretation gaps and enable
functionally equivalent implementation.

---

# Spec-Locked Functions

## 110–114: Automatic Semantic Linking & Domain Expansion

### 110. Structure-Based Meaning Recognition
Input:
- Current active node set (N)
- Related nodes within same PNG or linked PNGs
Output:
- Ranked related node list (R)
Priority Rule:
- Rank by (intersection count > direct relation count > temporal proximity)
Failure:
- If no structural linkage found → return EMPTY_SET (not hallucination)

---

### 111–114. Automatic Domain Expansion

Input:
- Primary topic node
- Neighboring nodes across category tags
Output:
- Expanded domain node list with explicit relation path
Threshold:
- Minimum 2 independent structural links required
Failure:
- If <2 links → no expansion performed

---

## 164–165: Multi-Perspective & Perspective Shift

### 164. Parallel Perspective Maintenance
Input:
- Active claim cluster
- Available perspective axes (economic, political, social, etc.)
Output:
- Independent reasoning trees per axis
Priority:
- Max 5 parallel trees to prevent explosion
Failure:
- If axis undefined → skip axis

---

### 165. Perspective Shift Reinterpretation
Input:
- Completed reasoning tree
- New perspective axis
Output:
- Recomputed reasoning using same node base
Failure:
- If recomputation yields identical tree → discard duplicate

---

## 170: Hypothesis Generation

Input:
- Intersection cluster with unresolved gaps
Output:
- Hypothesis claim tagged as STATUS=HYPOTHESIS
Constraint:
- Must reference at least 2 structural links
Failure:
- If fewer than 2 links → hypothesis generation denied

---

## 171–173: State & Time Weighted Reasoning

### 171. State Weighted Logic
Input:
- Claims with status (confirmed/rumor/hypothesis)
Output:
- Ordered reasoning path (confirmed > hypothesis > rumor)
Failure:
- If only rumor exists → explicit disclaimer required

---

### 172. Time-Range Comparison
Input:
- Claims with valid_from / valid_to
Output:
- Timeline comparison model
Failure:
- If time undefined → treat as timeless but flagged

---

### 173. Past-Point Answer Mode
Input:
- Query with time constraint
Output:
- Reasoning filtered to time <= query time
Failure:
- If no time match → UNKNOWN

---

## 176: Minimum Logical Density Threshold

Input:
- Candidate reasoning tree
Metric:
- Node_count >= 3 AND relation_count >= 2
Output:
- If threshold met → answer allowed
Failure:
- If below threshold → trigger re-search

---

## 196–201: Dialogue Mode & Safety

### 196. Speech Act Classification
Input:
- User utterance
Output:
- Label: QUESTION / CHAT / REQUEST / EMOTION / META
Failure:
- If ambiguous → default QUESTION

---

### 197. Mode Switching
Rule:
- QUESTION → Knowledge Mode
- CHAT → Conversation Mode
Restriction:
- Conversation Mode cannot alter knowledge base

---

### 198. Fact Boundary Enforcement
Rule:
- If claim not baked → must not present as fact
Failure:
- Return “Not yet established” response

---

### 199. Context Window
Rule:
- Maintain last N=10 turns
Failure:
- Beyond window → archived only

---

### 200–201. Conversation Objective Tracking
Input:
- Active conversation theme
Output:
- Maintained topic tag
Failure:
- If theme lost → ask clarifying question

---

# Completion Statement

With this Spec-Locked layer added,
functional equivalence becomes theoretically achievable,
provided that all other 215 functions are implemented
without omission.

# 🎨 Logic Protocol Registration Rule

새로운 논리 타입(색상)을 생성할 때:

1. 기존 타입과 의미 중복 여부 검사
2. 결정론적 타입 ID 생성 규칙:
   type_id = hash(logic_signature) % RESERVED_RANGE

3. 충돌 시:
   - 동일 signature → 기존 type_id 재사용
   - 다른 signature인데 충돌 발생 → linear_probe 방식으로 다음 ID 탐색

4. type registry는 append-only 로그로 관리
5. type 정의 변경 금지 (수정 대신 새로운 버전 type 생성)

이 규칙에 따라 논리 타입은 자율 생성 가능하되,
결정론은 유지된다.
