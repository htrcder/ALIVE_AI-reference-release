# 06. Execution Guidance (3 Steps, v4.1)

1) Citation Envelope 생성기 추가
   - reasoner 출력 직후 envelope builder 작성
   - agent.py에 safe_explain_v4_1() 추가 (Channel A 생성)

2) safe_render_v4_1() 구현 (Renderer)
   - LLM 출력은 Expression Channel로만 취급
   - Post-Validator:
     - `[[CIT:<claim_id>]]` 최소 1개 강제
     - “사실 단정 라인”에는 `[[CIT:` 태그 동반 강제
   - Renderer가 `<!--alive:cithash=...-->`를 후처리로 부착
   - Hash mismatch는 CI에서는 ABORT로 Gate Fail-fast

3) Gate 5개(A~E) 추가 후 pytest 통과 확인
   - LLM OFF: 기존 PASS 유지
   - LLM ON: 표현만 개선, verdict/근거 동일성 유지
   - Replay: LLM 0-call + Truth Channel 동일
   - Dialogue: SSOT 변화 0

성공 기준(권장 커맨드):

```powershell
pytest -q
python -m tools.run_goal2_full_gate --seed 12345
python -m tools.goal2_final_gate --seed 12345 --assume-full-gate
```


---
# 🔒 v2 업그레이드: 주관/객관 분리 강화 정책 추가

## FACT_STRICT_WITH_MEM_ACK 모드 (기본 활성)

1. SUBJECTIVE 정보는 [[MEM:...]] 태그로만 참조 가능.
2. OBJECTIVE 정보는 반드시 [[CIT:...]] 태그 필요.
3. SUBJECTIVE는 절대 OBJECTIVE의 근거로 사용 불가.
4. 사용자 취향은 트렌드/팩트 답변을 변경하지 않음.
5. 정치/사회 질문은 관점 나열 구조 사용.
6. 성향/정치성향 추론 금지.
7. LLM은 표현만 담당하며 SSOT write 불가.

## 추가 Gate 요구사항

- MEM이 CIT를 대체할 수 없는지 검증
- 취향이 팩트 랭킹에 영향 주지 않는지 검증
- Replay 중 subjective write 발생하지 않는지 검증
- LLM ON/OFF 시 verdict 동일성 검증

## 완료 조건

- 기존 Goal2 PASS 유지
- v4.1 Gate 유지
- 주관/객관 혼합 없음 검증 완료
