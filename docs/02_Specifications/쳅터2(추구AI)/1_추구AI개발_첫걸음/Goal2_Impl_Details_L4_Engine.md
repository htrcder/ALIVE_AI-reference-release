# Goal2_Impl_Details_L4_Engine — 교점 엔진 7모듈 I/O (Goal1 우선)

L4는 “교점 탐색/판결/충분성 판단”을 수행한다.
Goal2는 환각 위험이 가장 크므로, **근거 없는 생성**을 금지하고
Goal1 Reasoner를 우선 호출한다.

---

## 공통 입력/출력 타입

### Input
- `exportv5`: dict (Goal1 Strict JSON validator 통과)
- `mode`: "ask" | "global_scan"
- `budget`: {max_steps:int, max_nodes:int, timeout_ms:int}

### Output (EngineResult)
- `status`: "OK" | "UNKNOWN"
- `detail`: str
- `route`: {start:(x,y), target:(x,y), path:[(x,y)...]} | null
- `intersections`: [{a:(x,y), b:(x,y), weight:int}] | []
- `evidence`: [{claim_id:str, node:(x,y)}] | []   (raw text 금지)

---

## Module 1) Query Router
입력: exportv5.meta + nodes/edges  
출력: (start_coord, target_coord, scope)

결정론: 동일 exportv5 → 동일 라우팅

---

## Module 2) Expansion Planner
입력: scope + budget  
출력: expansion_plan (deterministic list)

금지: 랜덤/시간 의존

---

## Module 3) Intersection Finder
입력: expansion_plan + graph  
출력: intersections[] (정렬 규칙 고정)

정렬: (intersection_count desc, direct_rel_count desc, temporal_proximity asc)

---

## Module 4) Conflict Judge
입력: intersections + candidate paths  
출력: winner path or UNKNOWN

규칙: Goal1 LayerResolver/QCResult 규칙을 우선 사용

---

## Module 5) Sufficiency Judge
입력: winner path + evidence  
출력: OK/UNKNOWN

근거가 없으면 반드시 UNKNOWN

---

## Module 6) Backtracker
입력: UNKNOWN 상태 + budget 잔여  
출력: 다음 후보 탐색 또는 종료

종료 보장: budget 소진 시 종료

---

## Module 7) Reasoning Tree Exporter
입력: 위 결과들  
출력: 사용자 출력용 트리(SSOT 저장 금지)

---

## Abort 조건
- exportv5 validator 실패 → Abort
- banned-key 발견 → Abort
- LLM이 EngineResult를 “근거 없이” 구성하려는 흔적 발견 → Abort
